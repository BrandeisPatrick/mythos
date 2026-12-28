const test = (name, a, b) => { const f = b ?? a; __tests.push([name, f]); }; test.after = test.before = () => {}; test.skip = () => {}; export default test; export { test };
