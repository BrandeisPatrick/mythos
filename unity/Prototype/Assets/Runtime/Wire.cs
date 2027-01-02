using System;
using System.Collections.Concurrent;
using System.Net.WebSockets;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace Mythos.Prototype
{
#if UNITY_WEBGL && !UNITY_EDITOR
    /// <summary>The line in a browser: the page's own WebSocket, see Online.jslib.</summary>
    public sealed class Wire : IWire
    {
        [DllImport("__Internal")] static extern int MythosWireOpen(string url);
        [DllImport("__Internal")] static extern int MythosWireState(int id);
        [DllImport("__Internal")] static extern void MythosWireSend(int id, string text);
        [DllImport("__Internal")] static extern string MythosWireRead(int id);
        [DllImport("__Internal")] static extern void MythosWireClose(int id);

        readonly int id;
        public Wire(string url) => id = MythosWireOpen(url);
        public bool Open => MythosWireState(id) == 1;
        public bool Dead => MythosWireState(id) == 2;
        public void Send(string text) => MythosWireSend(id, text);
        public string Read() { var text = MythosWireRead(id); return string.IsNullOrEmpty(text) ? null : text; }
        public void Close() => MythosWireClose(id);
    }
#else
    /// <summary>The line on a Mac or a phone. It lives on threads of its own; the game only looks into the two queues.</summary>
    public sealed class Wire : IWire
    {
        const int Largest = 8192;
        readonly ClientWebSocket socket = new ClientWebSocket();
        readonly CancellationTokenSource stop = new CancellationTokenSource();
        readonly ConcurrentQueue<string> came = new ConcurrentQueue<string>(), goes = new ConcurrentQueue<string>();
        readonly SemaphoreSlim some = new SemaphoreSlim(0);
        volatile bool open, dead, closing;
        /// <summary>Why it broke, for the log.</summary>
        public string Trouble { get; private set; }
        /// <summary>Done once the line has ended.</summary>
        public readonly Task Ended;

        public Wire(string url) => Ended = Task.Run(() => Run(url));

        public bool Open => open && !dead;
        public bool Dead => dead && came.IsEmpty; // what came before the end is still read
        public string Read() => came.TryDequeue(out var text) ? text : null;
        public void Send(string text) { if (dead || closing) return; goes.Enqueue(text); some.Release(); }
        public void Close()
        {
            if (closing) return;
            closing = true;
            some.Release();
            if (!open) stop.Cancel(); else if (!dead) stop.CancelAfter(1500); // a dead line must not wait for a goodbye
        }

        async Task Run(string url)
        {
            try
            {
                using (var late = CancellationTokenSource.CreateLinkedTokenSource(stop.Token))
                {
                    late.CancelAfter(TimeSpan.FromSeconds(Room.Reach));
                    await socket.ConnectAsync(new Uri(url), late.Token).ConfigureAwait(false);
                }
                open = true;
                var writing = Write();
                await Listen().ConfigureAwait(false);
                closing = true;
                some.Release();
                await writing.ConfigureAwait(false);
            }
            catch (Exception e) // the line is broken; it is made again, whatever the reason
            {
                Trouble = e.Message;
#if UNITY_5_3_OR_NEWER
                if (!closing) UnityEngine.Debug.Log("The line broke: " + Trouble);
#endif
            }
            finally
            {
                dead = true;
                stop.Cancel();
                socket.Dispose();
            }
        }

        async Task Write()
        {
            try
            {
                while (true)
                {
                    await some.WaitAsync(stop.Token).ConfigureAwait(false);
                    while (goes.TryDequeue(out var text))
                        await socket.SendAsync(new ArraySegment<byte>(Encoding.UTF8.GetBytes(text)), WebSocketMessageType.Text, true, stop.Token).ConfigureAwait(false);
                    if (!closing) continue;
                    if (socket.State is WebSocketState.Open or WebSocketState.CloseReceived) await socket.CloseOutputAsync(WebSocketCloseStatus.NormalClosure, "", stop.Token).ConfigureAwait(false);
                    return;
                }
            }
            catch (Exception) { stop.Cancel(); }
        }

        async Task Listen()
        {
            var part = new byte[Largest];
            int n = 0;
            while (true)
            {
                var got = await socket.ReceiveAsync(new ArraySegment<byte>(part, n, Largest - n), stop.Token).ConfigureAwait(false);
                if (got.MessageType != WebSocketMessageType.Text) return;
                n += got.Count;
                if (got.EndOfMessage) { came.Enqueue(Encoding.UTF8.GetString(part, 0, n)); n = 0; }
                else if (n >= Largest) return; // the relay never sends so much at once
            }
        }
    }
#endif
}
