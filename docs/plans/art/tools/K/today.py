from PIL import Image
D='build/art/dir/B/'
n=['cindermaw','megalorn','dravenna','fluxara','cuculore','trileon']
W=Image.new('RGB',(6*320,480+400))
for i,x in enumerate(n): W.paste(Image.open(D+x+'.png').convert('RGB').resize((320,480),3),(i*320,0))
W.paste(Image.open(D+'smite.png').convert('RGB').resize((350,400),3),(0,480));W.paste(Image.open(D+'mirror.png').convert('RGB').resize((350,400),3),(350,480));W.paste(Image.open(D+'wide_fish.png').convert('RGB').resize((711,400),3),(700,480))
W.save('build/art/work_K/today.jpg',quality=88)
for x in n+['smite','mirror','wide_fish']: print(x, Image.open(D+x+'.png').size)
