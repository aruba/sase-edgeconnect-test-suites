from api.cli.flowscli import FlowsCli
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.spirent_helpers import *
from api.common.vrcli import *
from StcPython import StcPython
import pdb
import os
import sys
import random, time, re


#os.environ['PYTHONPATH']='/home/jenkins/Spirent/Spirent_TestCenter_5.19/Spirent_TestCenter_Application_Linux/API/Python:/home/jenkins/workspace/cindy_test/tools:/home/jenkins/workspace/cindy_test/selenium/tools/:/home/jenkins/workspace/cindy_test/sdwan_vm_deploy/utilities/'
#from StcPython import StcPython

class SystemVxoaSpirentPerformanceTempNew91TEST(FlowsHelpers, unittest.TestCase):
    """
    author: shchen
    """

    # Overload the 'init' method to initialize or change variable

    def init(self):
        #self.sp_names = ['nss-ecus', 'nss-ecxl', 'nss-ecxl-p']
        #self.routerId = "<redacted-ip>"
        #self.peer_ip = '<redacted-ip>'
        self.spirent_adv_expected = 27

    def setUp(self):
        self.skip_errors = True
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # appliances eclb is hub, ecxl,ecxlp are spokes.
        self.init()
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.spsession_shell1 = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell1)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs_info = createSpecificTgInfos(["nssecxl-tg1", "nssecxlp-tg1"], params_match_rule='full')
        self.tgs = [self.tgs_info[0], self.tgs_info[1]]       
        
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        #self.gmsrest.removeApplyOverlay()
        #self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        #configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.spsessions[0].execute("system auto-subnet bgp-redistribute enable")
        self.spsessions[0].execute("system auto-subnet ospf-redistribute enable")
        #self.spsessions[1].execute("system auto-subnet bgp-redistribute enable")
        #self.spsessions[1].execute("system auto-subnet ospf-redistribute enable")
        #self.mpls1_id = self.getGMS_intf_label_id("MPLS")     


    def chkVersion91(self):
        yes91 = False
        self.out1 = self.spsession_shell1.execute("sc show version | grep 'Release' | awk '{print $3}'")
        self.m1 = re.search("9\.1\.", self.out1)
        if self.m1 != None:
            self.yes91 = True
        else:
            self.yes91 = False
        return self.yes91
        

    def getUIapi(self):
        dFile = open("temp1", "a+")
        dFile1 = open("temp2", "a+")
        #dFile.write("{0}".format("version %s,Overlay 2,ACL 300,BGP 20k,faverage_value %d,%s\n" % (vxoa_version, average_value, msg)))
        #dFile.close()
        realt_a = {"type":"flow","name":"2","filter":"3"}
        
        for y in range(170):
            self.total = 0
            self.average = 0
            dFile.write("================ %s Time Start ==================== \n" % y)
            self.real_a1 = appliancePostBySp(RestURL.REALTIME_STATS1, realt_a, self.sps[0])
            self.step.genInfo(self.real_a1)
            
            self.step.genInfo(json.dumps(self.real_a1, indent=4))
            for key in list(self.real_a1.keys()):                
                if key == "CREATED":
                    self.out1 = self.real_a1[key]
                    self.step.genInfo(self.out1)
                    for a in self.out1:
                        self.step.genInfo(a[1])
                        dFile.write("%s \n" % a[1])
                        dFile1.write("%s \n" % a[1])
                        self.step.genInfo(" before add self.total : %s" % self.total)
                        self.total = a[1] + self.total
            self.step.genInfo(" after add 3 of them: %s " % self.total)
            self.step.genInfo(" before average self.average : %s" % self.average)
            self.average = int(self.total /3)
            self.step.genInfo(" %s Time Total : %s" % (y, self.total))
            self.step.genInfo(" %s Time Average : %s" % (y, self.average))
            dFile.write(" %s Time Total : %s \n" % (y, self.total))
            dFile.write(" %s Time Average : %s \n" % (y, self.average))
            time.sleep(3)
            self.step.genInfo(" ====================%s Time END ===========================\n " % y)
        dFile.close() 
        dFile1.close()
        
    def getFileDataToList(self):    
        dFile = open("temp1", "r")
        datalst = []
        datalst1 = []
        lines = dFile.readlines()
        for x in lines:
            self.m1 = re.search("[^(?!=)|^(\s\d+\s Time)]", x)
            if self.m1 == None:
                datalst.append(x)
        self.step.genInfo(datalst)
        for y in datalst:
            y = y.replace("\n", "")
            self.step.genInfo(y)
            datalst1.append(y)
        self.step.genInfo(" ================= ")
        self.step.genInfo(datalst1)
        datalst2 = []
        for z in datalst1:
            if z != "":
                z = int(z)
                datalst2.append(z)
        self.step.genInfo(" ================= ")
        self.step.genInfo(datalst2)
        maxnum = max(datalst2)
        self.step.genInfo(maxnum)
        for a in datalst2:
            if a == maxnum:
                maxidx = datalst2.index(a)
        self.step.genInfo(" max number index : %s" % maxidx )
        chk1 = 0
        for a in range(1,10):
            newidx1 = maxidx + a
            self.step.genInfo("newidx1 = %s" % newidx1)
            self.step.genInfo(datalst2[newidx1])
            newidx2 = newidx1 - 1
            self.step.genInfo("newidx2 = %s" % newidx2)
            self.step.genInfo(datalst2[newidx2])
            if datalst2[newidx1] == 0:
                break
            elif datalst2[newidx1] <= datalst2[newidx2]:
                chk1 = chk1 + 1
             
        self.step.genInfo("chk1 = %s" % chk1)                
            

       
    def getFileDataToList_Large(self, numbgp1):        
        dFile = open("temp1", "r")
        datalst = []
        datalst1 = []
        lines = dFile.readlines()
        for x in lines:
            self.m1 = re.search("[^(?!=)|^(\s\d+\s Time)]", x)
            if self.m1 == None:
                datalst.append(x)
        self.step.genInfo(datalst)
        for y in datalst:
            y = y.replace("\n", "")
            #self.step.genInfo(y)
            datalst1.append(y)
        self.step.genInfo(" ================= ")
        self.step.genInfo(datalst1)
        datalst2 = []
        for z in datalst1:
            if z != "":
                z = int(z)
                datalst2.append(z)
        self.step.genInfo(" =================  datalst2 ====================== Start ========================= ")
        self.step.genInfo(datalst2)
        maxnum = max(datalst2)
        self.step.genInfo("       maxnum = %s     " % maxnum) 
        self.step.genInfo(" =================  datalst2 ====================== END ============================")
               
        self.total = len(datalst2)
        self.step.genInfo(" TOTAL: %s" % self.total)
        datalst3 = []
        for a in datalst2:
            #self.step.genInfo(a)
            if a > 10:
                getidx = datalst2.index(a)
                break
        self.step.genInfo(" start bigger than 0 index = %s " % getidx)
        self.step.genInfo(" 0 before this number = %s" % datalst2[getidx])
        datalst3 = datalst2[getidx::]
        self.step.genInfo(" =================  datalst3 ====================== Start ========================= ")
        self.step.genInfo(datalst3)
        self.step.genInfo(" =================  datalst3 ====================== END ============================")
        self.total = len(datalst3)
        theone = 0
        self.flag1 = 0
        for a in range((self.total-1)):
            b = a +1
            if datalst3[b] > datalst3[a] and datalst3[b] > theone:
                self.flag1 = 0
                self.step.genInfo(" first if datalst3[b] = %s   " % datalst3[b])
                self.step.genInfo(" first if datalst3[a] = %s   " % datalst3[a])
                theone = datalst3[b]
                self.step.genInfo(" first if theone = %s  " % theone)
            else:
                if datalst3[b] < theone:
                    self.step.genInfo(" second if datalst3[b] = %s   " % datalst3[b])
                    self.step.genInfo(" second if theone = %s  " % theone)
                    self.flag1 = self.flag1 + 1
                    if self.flag1 == 10:
                        self.step.genInfo(" Reached the max flow number already, following flow numbers are dropping . ")
                        break
                else:
                    theone = datalst3[b]
                    self.step.genInfo(" else theone = %s   " % theone)
                    self.flag1 = 0
                
        self.step.genInfo("  the one = %s      " % theone) 
        #if self.boost == True:
        #    fName = 'SpirentflowData_For_%s_boost.txt' % self.sps[0]['name']
        #else:
        #    fName = 'SpirentflowData_For_%s.txt' % self.sps[0]['name']        
        #localTime = datetime.datetime.now()
        #msg = localTime.strftime("%Y-%m-%d-%H:%M:%S")   
        #vxoa_version = getApplianceVersion(self.spsessions[0], 'full')        
        #plotFile = open(fName, "a+")
        #plotFile.write("{0}".format("version %s,Overlay 2,ACL 300,BGP %s,faverage_value %d,%s\n" % (vxoa_version, numbgp1, maxnum, msg)))
        #plotFile.close()         
        
        
        
        
        '''
        datalst4 = []
        for b in datalst3:
            if b == 0:
                getidx1 = datalst3.index(b)
                break
        self.step.genInfo(" after the index are 0 = %s" % getidx1)
        self.step.genInfo(" Are 0 after this number = %s" % datalst3[getidx1])
        datalst4 = datalst3[0:getidx1]        
        self.step.genInfo(datalst4)        
               
        maxnum = max(datalst4)
        self.step.genInfo("       maxnum = %s     " % maxnum)    
    
    
    
        
        dFTemp2 = open("temp2", "r")
        dlst1 = dlst2 = []
        lines = dFTemp2.readlines()
        for x in lines:
            x = x.replace("\n", "")
            dlst1.append(x)
        self.step.genInfo(dlst1)
        #self.total = len(dlst1)
        for y in range(len(dlst1)):
            if dlst1[y] != "":
                con1 = int(dlst1[y])
                dlst2.append(con1)
        self.step.genInfo(dlst2)
        maxnum = max(dlst2)
        self.step.genInfo(" maxnum = %s" % maxnum)
        dFTemp2.close()
        
        
        
        datalst = []
        datalst1 = []
        lines = dFile.readlines()
        for x in lines:
            self.m1 = re.search("[^(?!=)|^(\s\d+\s Time)]", x)
            if self.m1 == None:
                datalst.append(x)
        self.step.genInfo(datalst)
        for y in datalst:
            y = y.replace("\n", "")
            self.step.genInfo(y)
            datalst1.append(y)
        self.step.genInfo(" ================= ")
        self.step.genInfo(datalst1)
        datalst2 = []
        for z in datalst1:
            if z != "":
                z = int(z)
                datalst2.append(z)
        self.step.genInfo(" ================= ")
        self.step.genInfo(datalst2)
        maxnum = max(datalst2)
        self.step.genInfo(maxnum)
        for a in datalst2:
            if a == maxnum:
                maxidx = datalst2.index(a)
        self.step.genInfo(" max number index : %s" % maxidx )
        chk1 = 0
        for a in range(1,10):
            newidx1 = maxidx + a
            self.step.genInfo("newidx1 = %s" % newidx1)
            self.step.genInfo(datalst2[newidx1])
            newidx2 = newidx1 - 1
            self.step.genInfo("newidx2 = %s" % newidx2)
            self.step.genInfo(datalst2[newidx2])
            if datalst2[newidx1] == 0:
                break
            elif datalst2[newidx1] <= datalst2[newidx2]:
                chk1 = chk1 + 1
             
        self.step.genInfo("chk1 = %s" % chk1)                
        '''            