import sys,film,os
for i in map(int,sys.argv[1:]):
    film.render(i,film.D+f'sc/{i}.mp4'); print('scene',i,flush=True)
