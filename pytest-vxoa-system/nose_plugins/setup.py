import sys
import os
import subprocess

pathlist = sys.path
prefix = sys.prefix
dest = ""

for i in pathlist:
    if i.find(prefix) == 0 and os.path.isdir(i):
        r = subprocess.getoutput('find %s -name logcapture.py' % i)
        if r:
            dest = os.path.dirname(r) + '/'
            break

src = os.path.dirname(os.path.abspath(__file__)) + '/'        
result = []
filelist = ["logcapture.py ", "xunit.py "]
setup = "successful"
for f in filelist:
    result = subprocess.getstatusoutput('cp ' + src + f + dest)
    if result[0] != 0:
        setup = "failed"
        print((result[1]))
    else:
        print((dest + f + "replaced"))
print(("installation is %s" % setup))
