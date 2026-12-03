import string
import telnetlib
#import sys
# Password:
# VR3>en
# Password:
# VR3#conf t
# VR3(config)#
class TelnetTools:

    def __init__(self, IpAddr, UserName, PassWord, Port):
        # The IP address and other params required to communicate with device via Telnet
        self.TelnetIp = IpAddr
        self.TelnetUn = UserName
        self.TelnetPw = PassWord
        self.TelnetPort = Port
        #self.TelnetCmd = Command
        self.TelnetRsp = ''
        self.TelnetInst = 0

    def TelnetOpen(self,unprompt = "Username: "):
        self.TelnetInst = telnetlib.Telnet(self.TelnetIp, self.TelnetPort)
        # Handle user name
        if self.TelnetUn:
            unprompt = unprompt.encode('utf-8')
            resp = self.TelnetInst.read_until(unprompt, 5)
            if unprompt in resp:
               print(resp)
            else:
               return 0
            #self.TelnetInst.write("%s\r" % self.TelnetUn)
            self.TelnetInst.write(b"%s\r" % self.TelnetUn.encode('utf-8'))
        # Handle password
        passprompt = "Password: ".encode('utf-8')
        resp1 = self.TelnetInst.read_until(passprompt, 5)
        if passprompt in resp1:
           print(resp1)
        else:
           return 0
        #self.TelnetInst.write("%s\r" % self.TelnetPw)
        self.TelnetInst.write(b"%s\r" % self.TelnetPw.encode('utf-8'))
        # send en
        #firstPrompt = '>'
        #resp2 = self.TelnetInst.read_until(firstPrompt, 5)
        #self.TelnetInst.write("en\r")
        #resp3= self.TelnetInst.read_until(passprompt, 5)
        #if string.count(resp1, passprompt):
        #   print resp3
        #else:
        #   return 0
        #self.TelnetInst.write("%s\r" % self.TelnetPw)
        #enPrompt = '#'
        resp2 = self.TelnetInst.read_until('#'.encode('utf-8'), 5)
        
        if 0:
            # send conf t
            self.TelnetInst.write("conf t\r")
            confPrompt = '(config)#'.encode('utf-8')
            resp2 = self.TelnetInst.read_until(confPrompt, 5)

        
    def TelnetCommand(self, TelnetCmd):
        cPrompt = '#'.encode("utf-8")
        self.TelnetInst.write(b"%s\r" % TelnetCmd.encode('utf-8'))
        resp = self.TelnetInst.read_until(cPrompt, 20)
        return resp
  
    def TelnetList(self, inCmdList):
        cPrompt = '#'.encode("utf-8")
        resp = []
        for line in inCmdList:
            self.TelnetInst.write(b"%s\r" % line.encode("utf-8"))
            ret = self.TelnetInst.read_until(cPrompt, 5)
            resp.append(ret)
        return resp
 
    def TelnetClose(self):
        #self.TelnetInst.close()
        self.TelnetInst.write(b"exit\r")
        self.TelnetInst.write(b"quit\r")
 
 
        