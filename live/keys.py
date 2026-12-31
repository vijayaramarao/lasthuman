import socket,sys,time
from PIL import Image
s=socket.socket(socket.AF_UNIX)
s.connect('vm.sock')
def cmd(c):
 s.sendall((c+'\n').encode())
 time.sleep(.1)
 s.recv(65535)
for a in sys.argv[1:]:
 if a.startswith('+'):time.sleep(float(a[1:]))
 elif a=='quit':s.sendall(b'quit\n');quit()
 elif a.startswith(':'):cmd('sendkey '+a[1:])
 else:
  for k in a+'\n':
   cmd('sendkey '+{'\n':'ret','/':'slash',' ':'spc'}.get(k,('shift-'+k.lower()) if k.isupper() else k)+' 30')
time.sleep(.5)
cmd('screendump /work/frame.ppm')
time.sleep(.4)
im=Image.open('frame.ppm')
im.thumbnail((850,650))
im.save('frame.png',optimize=True)
