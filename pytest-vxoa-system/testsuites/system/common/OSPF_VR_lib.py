from api.common.apmgm_dependency import *
#from api.common.temp_dependency import *
from testsuites.system.common.TelnetTools import *
from conftest import assert_equal
import pprint
import re
import string
import telnetlib

class OSPF_VR_lib(object):
    def __init__(self):
        self.step = StepGenerator(self.__class__.__doc__)

    def config_VR_OSPF(self, ospfc):
        self.ospfc=ospfc
        for x in self.ospfc:
            ret=self.vrhandle.TelnetCommand(x)

    def parse_VR_route_ospf(self,rtable):
        '''
             parse the output of 'show ip route ospf'
             '''
        if isinstance(rtable, bytes):
            rtable = rtable.decode("utf-8")
        self.rtable=rtable
        rtable1=self.rtable.split('\n')
        self.rtable1=rtable1
        self.vrRoute={}
        count=0
        for x in self.rtable1[14:]:
            m1=re.search(r'O\s+', x)
            if m1 != None:
                count+=1
                self.vrRoute['Total']=count        
                self.newrtable=self.rtable1[15:]
                for y in range(count):
                    self.vrRoute[y]={}
                    m1=re.search(r'O\s+', self.newrtable[y])
                    if m1 != None:
                        aa1=self.newrtable[y].split()
                        self.vrRoute[y].update({'Type': aa1[0]})
                        m2=re.search(r'[IEN]', aa1[1])
                        if m2 != None:
                            self.vrRoute[y].update({'Type1': aa1[1]})
                            self.vrRoute[y].update({'IP': aa1[2]})
                            self.vrRoute[y].update({'Metric_Dist': aa1[3]})
                            self.vrRoute[y].update({'via_ip': aa1[4:6]})
                            self.vrRoute[y].update({'time_up': aa1[6]})
                            self.vrRoute[y].update({'interface': aa1[-1]})
                        else:
                            self.vrRoute[y].update({'IP': aa1[1]})
                            self.vrRoute[y].update({'Metric_Dist': aa1[2]})
                            self.vrRoute[y].update({'via_ip': aa1[3:5]})
                            self.vrRoute[y].update({'time_up': aa1[5]})
                            self.vrRoute[y].update({'interface': aa1[-1]})
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(self.vrRoute)
        return self.vrRoute

    def parse_VR_ospf_rib(self, Ribtable):
        '''
             parse out the output of show ip ospf rib
             '''
        if isinstance(Ribtable, bytes):
            Ribtable = Ribtable.decode("utf-8")
        self.Ribtable = Ribtable.replace("\r", "")
        self.Ribtable1 = self.Ribtable.split('\n')
        self.Ribd={}
        count=0
        self.newRib=self.Ribtable1[10:]
        print(" HERE  ")
        print(self.newRib)
        print(" HERE  ")
        for x in self.newRib:
            m1=re.search(r'\*', x)
            if m1 != None:
                count+=1
                self.Ribd['Total']= count
                print('count: %s' % count)
        y=-1
        for x in self.newRib:
            b1=x.replace(',','')
            m1=re.search(r'\*', b1)
            if m1 != None:
                y+=1
                self.Ribd[y]={}
                aa1=b1.split()
                self.Ribd[y].update({'IP':aa1[1]})
                self.Ribd[y].update({'Type':aa1[2]})
                self.Ribd[y].update({'Cost':aa1[4]})
                self.Ribd[y].update({'Fwd_cost':aa1[-3]})
                self.Ribd[y].update({'tag':aa1[-1]})        
                m2=re.search(r'via',b1)
                if m2 != None:
                    aa2=x.split()
                    self.Ribd[y].update({'via':aa2[1]})
                    self.Ribd[y].update({'Interface':aa2[-1]})
    
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(self.Ribd)
        return self.Ribd

    def getVRNum(self,vrname):
        self.vrname=vrname
        m=re.search(r'\d+', self.vrname)
        if m != None:
            self.vr_num=m.group()  
        return self.vr_num

    def VRRoute(self, ipa, out1):
        self.ipa=ipa
        self.out1=out1
        flag1=count=0
        while count <=10:
            time.sleep(10)
            self.vrD=self.parse_VR_ospf_rib(self.out1)
            print(self.vrD)
            t1=self.vrD['Total']
            for y in range(int(t1)):
                if self.vrD[y]['IP'] == self.ipa:
                    self.step.genInfo('== Found %s in VR show ip ospf rib ==' % self.ipa)
                    flag1=1
                    return flag1
            count+=1        
        return flag1

    def parse_VR_route_table(self, out1):
        if isinstance(out1, bytes):
            out1 = out1.decode("utf-8")
        a1 = out1.split('\n')
        self.step.genInfo(a1)
        a1 = a1[12:]
        self.vrrD={}
        count=0
        self.list1=[]
        for x in a1:
            m=re.search(r'\d+.\d+.\d+.\d+', x)
            if m != None:
                count+=1
                self.list1.append(x)
        print(count)
        self.vrrD['Total']=count
        for x in range(count):
            self.vrrD[x]={}
            aa1=self.list1[x].split()
            self.vrrD[x].update({'type':aa1[0]})
            if aa1[0] == 'O':
                self.vrrD[x].update({'type_1':aa1[1]})
                self.vrrD[x].update({'IP':aa1[2]})
                self.vrrD[x].update({'metric':aa1[3]})
                self.vrrD[x].update({'Nexthop':aa1[4:]})
            else:
                self.vrrD[x].update({'IP':aa1[1]})
                self.vrrD[x].update({'metric':aa1[2]})
                self.vrrD[x].update({'Nexthop':aa1[3:]})
        
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(self.vrrD)
        return self.vrrD

    def parse_VR_route_table_vlan(self, out1):
        if isinstance(out1, bytes):
            out1 = out1.decode("utf-8")
        a1=out1.split('\n')
        a1=a1[12:]
        self.vrrD={}
        y=count=0
        self.list1=[]
        for x in a1:
            m=re.search(r'\d+.\d+.\d+.\d+', x)
            if m != None:
                count+=1
                self.list1.append(x)
        print(count)
        self.vrrD['Total']=count
        print(" THE TOTAL COUNT : %s" % count)
        y=0
        for x in range(count):
            self.vrrD[x]={}
            aa1=self.list1[x].split()            
            self.step.genInfo(aa1)
            m=re.search(r'\d+\.\d+\.\d+\.\d+', aa1[0])
            if m == None:
                self.vrrD[x].update({'type':aa1[0]})
                if len(aa1) <= 2 and aa1[0] == 'O':               
                    m=re.search(r'\d+\.\d+\.\d+\.\d+', aa1[1])
                    if m != None:
                        self.vrrD[x].update({'IP':aa1[1]})
                        y=x+1
                        bb1=self.list1[y].split()
                        print(bb1)
                        self.vrrD[x].update({'metric':bb1[0]})
                        self.vrrD[x].update({'Nexthop':bb1[2]})
                        self.vrrD[x].update({'Interface':bb1[-1]})
                    else:
                    
                        self.vrrD[x].update({'IP':aa1[2]})
                        y=x+1
                        bb1=self.list1[y].split()
                        self.vrrD[x].update({'metric':bb1[0]})
                        self.vrrD[x].update({'Nexthop':bb1[2]})
                        self.vrrD[x].update({'Interface':bb1[-1]})      
                elif len(aa1) >= 8 and aa1[0] == 'O':
                    self.vrrD[x].update({'ospf_type':aa1[1]})
                    self.vrrD[x].update({'IP':aa1[2]})                
                    self.vrrD[x].update({'metric':aa1[3]})
                    self.vrrD[x].update({'Nexthop':aa1[5]})
                    self.vrrD[x].update({'Interface':aa1[-1]})
                                     
                else: 
                    self.vrrD[x].update({'IP':aa1[1]})
                    self.vrrD[x].update({'metric':aa1[2]})
                    self.vrrD[x].update({'Nexthop':aa1[3:]})
            else:
                self.vrrD[x].update({'IP':aa1[0]})
                self.vrrD[x].update({'Info':aa1[1::]})
                           
        pp=pprint.PrettyPrinter(indent=4)
        pp.pprint(self.vrrD)
        return self.vrrD

    def ChkVR_a_route(self, ipa, dd1):
        self.ipa=ipa
        self.dd1=dd1
        flag=0
        num=self.dd1['Total']
        print("value of num: %s" % num)
        for x in range(num):
            if self.dd1[x]['IP'] == ipa:
                flag=1
                return flag
        return flag

    def ShowIpOSPFNeighbor2(self, out1):
        if isinstance(out1, bytes):
            out1 = out1.decode("utf-8")
        vrOspf={}
        out2=out1.split('\n')
        self.step.genInfo(out2)        
        return out2

    def ShowIpOspfNeighbor(self, out1, routerid, full=0):
        #time.sleep(15)
        self.step.genInfo(out1)
        self.step.genInfo('\n\n')
        self.step.genInfo(routerid)
        self.step.genInfo(' ** **     ** **    ')
        count=0
        flag=0
        vrOspf={}
        out2=str(out1).split('\n')
        if len(out2) <= 1:
            out2 = str(out1).split('\n')
        self.step.genInfo(out2)

        if len(out2) <= 1:
            out2 = str(out1).split('\\n')
        self.step.genInfo(out2)

#        while count <= 10:            
        for x in out2:
            m=re.search('\d+\.\d+\.\d+\.\d+', x)
            if m != None:
                if m.group() == routerid:
                    vrOspf['IP']=routerid
                    out3=x.split()
                    self.step.genInfo('This is %s' % out3)
                    vr1State=out3[2]
                    m1=re.search('(\w+)\/(\w+)', vr1State)
                    State1=m1.group(1)
                    self.step.genInfo('State1: %s' % m1.group(1))                       
                    Sname=m1.group(2)
                    self.step.genInfo('Sname: %s' % m1.group(2))
                    vrOspf['Priority']=out3[1]
                    vrOspf['State/Ospf_role']=out3[2]
                    vrOspf['State']=State1
                    vrOspf['Ospf_role']=Sname
                    vrOspf['Dead_time']=out3[3]
                    vrOspf['Adress']=out3[4]
                    vrOspf['Interface']=out3[-1]
                    pp=pprint.PrettyPrinter(indent=4)
                    pp.pprint(vrOspf)
                    return vrOspf

    def ShowIpBgpNeighbor(self, out1, ipadd):
        self.step.genInfo(out1)
        if isinstance(out1, bytes):
            out1 = out1.decode("utf-8")
        out2=out1.split('\n')
        yesup = 'no'
        self.step.genInfo(json.dumps(out2, indent = 4))
        for x in out2:
            m1 = re.search('BGP state = (\w+)', x)
            if m1 != None:
                self.step.genInfo(m1.group(1))
                if m1.group(1) == 'Established':
                    yesup = 'yes'
                    return yesup
                    
        return yesup

    def ShowIPInterfaceBrief(self, out1):
        pass

    def ShowIpRouteOSPF(self, r1):
        self.step.genInfo(r1)
        if isinstance(r1, bytes):
            r1 = r1.decode("utf-8")
        self.out1 = r1.split('\n')
        self.step.genInfo(json.dumps(self.out1, indent=4))
        self.out1 = self.out1[11:]
        self.step.genInfo(" ================ ")
        self.step.genInfo(json.dumps(self.out1, indent=4))
        return self.out1

    def Show_Ip_BGP_route(self, out1, ipa):
        flag1 = "no"
        self.step.genInfo(out1)
        if isinstance(out1, bytes):
            out1 = out1.decode("utf-8")
        out1 = out1.split('\n')
        self.step.genInfo(out1) 
        for x in out1:
            m = re.search(r'\s+(\d+\.\d+\.\d+\.\d+) from %s' % ipa, x)
            if m != None:
                nexthop = m.group(1)
                return nexthop
            else:
                flag1 = "no"
        return flag1

    def parse_Ip_BGP_route(self, out1):
        self.step.genInfo(out1)
        if isinstance(out1, bytes):
            out1 = out1.decode("utf-8")
        out1 = out1.split('\n')
        self.step.genInfo(json.dumps(out1, indent=4))   
        out2 = out1[8::]
        self.step.genInfo(json.dumps(out2, indent=4))        
        self.bgpD = {}
        cnt1 = len(out2)
        for x in range(cnt1):
            self.bgpD[x] = {}
            out2[x].replace('\\r', '')
            m1 = re.search(r'(\d+\.\d+\.\d+\.\d+\/\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(.*)', out2[x])
            if m1 != None:

                self.bgpD[x]['Ip']=m1.group(1)
                self.bgpD[x]['Nexthop']=m1.group(2)
                self.bgpD[x]['Metric']=m1.group(3)
                self.bgpD[x]['LocPrf']=m1.group(4)
                self.bgpD[x]['Weight']=m1.group(5)
                self.bgpD[x]['Path']=m1.group(6)

        self.step.genInfo(json.dumps(self.bgpD, indent=4))
        return self.bgpD

    def ShowIpBGP_Summary(self, out1, ipaddress):  
        self.step.genInfo(out1)
        if isinstance(out1, bytes):
            out1 = out1.decode("utf-8")
        self.out2 = out1.split('\n')
        # self.step.genInfo(json.dumps(self.out2, indent=4))
        self.out3 = self.out2[12::]
        # self.step.genInfo(json.dumps(self.out3, indent=4))
        self.out4 = []
        for x in self.out3:
            r1 = x.replace('\\r', '')
            self.out4.append(r1)

        self.t1 = len(self.out4)
        for x in range(int(self.t1)):
            self.step.genInfo(self.out4[x])

        for x in range(int(self.t1)):
            self.step.genInfo(self.out4[x])
            m = re.search(r'(\d+\.\d+\.\d+\.\d+)', self.out4[x])

            if m != None:
                if m.group() == ipaddress: 
                    self.txt1 = self.out4[x].split(' ')
                    self.step.genInfo(self.txt1)  
                    return self.txt1[-1]
