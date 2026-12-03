import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint
import pytz, datetime



pytestmark = [
    pytest.mark.keyrC03Alarm2,
    pytest.mark.keyCGroup,
    pytest.mark.ipsec_key_rotation,
    pytest.mark.skip()
]
class TestKeyRotate_c03_alarm_Unable_Create_andClear(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21222: Key rotation 3 hours, admin down ecva mgmt0, after 120 minutes, has Unable alarm, up ecva mgmt0, Unable alarm cleared.
    author: cindy chao
    """

    def init(self):
        pass

    def test_keyRotate_tc15_c03_alarm_Unable_Create_andClear(self):
        
        self.step.genStep(" Config ipsec key 3 hour. ")
        self.enableKeyRotation_3hours()
        #self.enableKeyRotation() 
        self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
        self.step.genInfo(" Get key rotation active key stuff. ")
        self.step.genInfo(json.dumps(self.ikelessHistory1, indent=4))
        for key in list(self.ikelessHistory1.keys()):
            if key == "activeSeedId":
                activeId_1 = self.ikelessHistory1[key]
                self.step.genInfo("activeId_1 : %s" % activeId_1)
                continue
            if key == "newSeedId":
                newId_1 = self.ikelessHistory1[key]
                self.step.genInfo("newId_1 : %s" % newId_1)
                continue
            if key == "previousActiveSeedId":
                pre_activeId_1 = self.ikelessHistory1[key]
                self.step.genInfo("pre_activeId_1 : %s" % pre_activeId_1)        
                continue
                            
        if activeId_1 == newId_1:
            raise AssertionError(" There should be a new KEY generated. ")        
        self.step.genStep(" Modify overlay wan port primary have MPLS1 and INET1. ")    
        self.modify_overlay()
        self.step.genStep(" Apply interface labels on appliances.")
        self.assignLabelOnInterface(0, "wan0", self.mpls1_id)   
        self.assignLabelOnInterface(0, "wan1", self.inet1_id)
        self.assignLabelOnInterface(1, "wan0", self.mpls1_id)
        self.assignLabelOnInterface(1, "wan1", self.inet1_id)
        self.assignLabelOnInterface(2, "wan0", self.mpls1_id)
        self.assignLabelOnInterface(2, "wan1", self.inet1_id)
        self.step.genInfo(" wait 60 seconds to push interface labels down to each appliance. ")
        
        self.step.genStep(" apply RealTime overlay to appliances. ")
        self.apply_BIO_to_3appliance(1)
        
        self.step.genStep(" Make sure all tunnels are up. ")
        self.check_appliance_tunnel(0) 
        self.check_appliance_tunnel(1)
        self.check_appliance_tunnel(2)
                
        self.step.genStep(" Active and new key are the same key. ")
        isworking = 0
        for x in range(60):
            time.sleep(10)
            self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
            self.step.genInfo(" Get key rotation active key stuff. ")
            self.step.genInfo(json.dumps(self.ikelessHistory1, indent=4))
            for key in list(self.ikelessHistory1.keys()):
                if key == "activeSeedId":
                    activeId_2 = self.ikelessHistory1[key]
                    self.step.genInfo("activeId_2 : %s" % activeId_2)
                    continue
                if key == "newSeedId":
                    newId_2 = self.ikelessHistory1[key]
                    self.step.genInfo("newId_2 : %s" % newId_2)
                    continue
                if key == "previousActiveSeedId":
                    pre_activeId_2 = self.ikelessHistory1[key]
                    self.step.genInfo("pre_activeId_2 : %s" % pre_activeId_2)        
                    continue
                
            if activeId_2 == newId_2:
                self.step.genInfo(" activeId_2 and newId_2 are the same .")
                isworking = 1
                break
            else:
                self.step.genInfo (" activeId_2 and newId_2 are not the same. ")
                
        if isworking == 0:
            raise AssertionError(" activeId_2 and newId_2 should not be the same. ")                  
          
        ##########################################
        self.step.genStep(" Inside TG, login ECVA to shutdown ecva mgmt0")
        self.a1 = self.tgs[0]['tgsess'].execute("cd /root/.ssh")
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("rm known_hosts")
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("yes")
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("touch known_hosts")
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("chmod 777 known_hosts")
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("sshpass -p " + lab_credentials.get('lab_password') + (" ssh -o StrictHostKeyChecking=no admin@" + lab_credentials.get('ip_1312')), timeout=60 )
        #self.a1 = self.tgs[0]['tgsess'].execute("sshpass -p <redacted> ssh -o StrictHostKeyChecking=no admin@<redacted-ip>", timeout=60 )
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("enable\n", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("config t \n", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("no interface mgmt0 dhcp \n", timeout=60)
        self.step.genInfo(self.a1)        
        self.a1 = self.tgs[0]['tgsess'].execute(("interface mgmt0 ip address " + lab_credentials.get('ip_2139') + " /24"), timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("exit", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("exit", timeout=60)
        self.step.genInfo(self.a1)        
        
        ##########################################
         
        self.step.genStep(" Wait 125 minutes to catch Unable to activate IPSec UDP Key Material alarm. ")
        time.sleep(7500)
        ##########################################

        #self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id = self.appliance_ne_id()   
        
        self.ecva_serial = "00-1B-BC-09-B5-C1"
        self.ecvb_serial = "00-1B-BC-09-B5-A9"
        self.ecvc_serial = "00-1B-BC-09-B5-AB"
        
        self.flag1 = self.flag2 = 0
        apps = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(json.dumps(apps, indent=4))
        
        #self.ecva_ne_id = filter(lambda x: x["serial"] == self.ecva_serial, apps)[0]["id"]
        #self.step.genInfo(" self.ecva_ne_id : %s " % self.ecva_ne_id)
        
        self.ecvb_ne_id = [x for x in apps if x["serial"] == self.ecvb_serial][0]["id"]
        self.step.genInfo(" self.ecvb_ne_id : %s " % self.ecvb_ne_id)
        
        self.ecvc_ne_id = [x for x in apps if x["serial"] == self.ecvc_serial][0]["id"]
        self.step.genInfo(" self.ecvc_ne_id : %s " % self.ecvc_ne_id)
        
        
        self.getA = self.gms = []
        self.getA1 = self.getB1 = self.getC1 = []
        self.A = self.A1 = 0
        
        self.idB = {
                "ids": [
                    self.ecvb_ne_id, self.ecvc_ne_id
                ]
            }
            
        #self.idB = {
        #        "ids": [
        #            self.ecva_ne_id, self.ecvb_ne_id, self.ecvc_ne_id
        #        ]
        #    }    
           
            
        z = 0
        while z < 240:    
            self.a2 = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_VIEW_ALL_10000, self.idB)
            #self.a2 = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_VIEW_ALL)
            self.step.genInfo(json.dumps(self.a2, indent=4))
            #self.step.genInfo(" ========================================= ")    
            
            time.sleep(5)  
            self.step.genInfo(" ************************ ")
            self.step.genInfo(" Loop Count : %s " % z)   
            self.step.genInfo(" ************************ ")            
            for AB in self.a2:
                for key in AB:
                    if key == "id":
                        if AB[key] == "6815841":
                            self.getA = 1
                            if (AB in self.getA):
                                self.step.genInfo(" Already Exist in List. ")
                            else: 
                                self.getA.append(AB)                                  
            self.step.genInfo(" FOLLOWING self.getA appliance dump ")                
            self.step.genInfo(json.dumps(self.getA, indent=4))        
            self.step.genInfo(" ========================================= ") 
            
            self.a3 = getGmsRestSession(GmsRestURL.ALARM_GMS_ALL)
            self.step.genInfo(json.dumps(self.a3, indent=4))
            for A in self.a3:
                for key in A:
                    if key == "source":
                        if A[key] == "/orchestration/ikeless":
                            if (A in self.gms):
                                self.step.genInfo(" Already EXIST in self.gms. ")
                            else:
                                self.gms.append(A)
            self.step.genInfo(" FOLLOWING self.gms json dump ")
            self.step.genInfo(json.dumps(self.gms, indent=4))        
            self.step.genInfo(" ========================================= ")                                
            
            if len(self.getA) != 0 and len(self.gms) != 0:
                self.step.genInfo(" Got appliance alarm and gms alarm. ")
                z = 500
                break
            else:                
                z = z + 1
                            
        if z != 500:
            raise AssertionError(" Not get either appliance alarm or gms alarm or both." )
            
        
        ################################################
        self.step.genStep(" Inside TG, login ECVA to NO shutdown ecva mgmt0")
          
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tgs[0]['tgsess'].execute("ls" )
        
        self.a1 = self.tgs[0]['tgsess'].execute("sshpass -p " + lab_credentials.get('lab_password') + (" ssh -o StrictHostKeyChecking=no admin@" + lab_credentials.get('ip_1312')), timeout=60 )
        #self.a1 = self.tgs[0]['tgsess'].execute("sshpass -p <redacted> ssh -o StrictHostKeyChecking=no admin@<redacted-ip>", timeout=60 )
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("enable\n", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("config t \n", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("no interface mgmt0 ip address", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("interface mgmt0 dhcp", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("exit", timeout=60)
        self.step.genInfo(self.a1)
        self.a1 = self.tgs[0]['tgsess'].execute("exit", timeout=60)
        self.step.genInfo(self.a1)    
        time.sleep(20)        
        
        ##########################################
               
        #time.sleep(60)
        #self.step.genStep(" Regain ecva ssh handler after no shut mgmt0 ")
        #self.spsessions[0].close()
        #self.spsessions[0] = ApplianceSession(self.sps[0])
        #self.a = self.spsessions[0].execute('show version')
        #self.step.genInfo(self.a)        
        
    
        ##########################################
        self.find1 = self.find2 = 0
        for a in self.getA:
            for key in a:
                if key == "description":
                    self.m1 = re.search(r"Unable to activate IPSec UDP Key Material, IPSec UDP tunnels will go down without activation.", a[key])
                    if self.m1 != None:
                        self.find1 = 1
                        self.step.genInfo(" Found Unable to activate IPSec UDP Key Material in gms appliance alarm gms. ")
                    else:
                        self.find1 = 0
                        self.step.genInfo(" Not find Unable to activate IPSec UDP Key Material in gms appliance alarm gms. ")
                        
        for b in self.gms:
            for key in b:
                if key == "description":
                    self.m1 = re.search(r"Unable to activate IPSec UDP Key Material, IPSec UDP tunnels will go down without activation.", b[key])
                    if self.m1 != None:
                        self.find2 = 1
                        self.step.genInfo(" Found Unable to activate IPSec UDP Key Material in gms alarm api. ")
                    else:
                        self.find2 = 0
                        self.step.genInfo(" Not find Unable to activate IPSec UDP Key Material in gms alarm api. ")
                        
    
        if self.find1 == 1 and self.find2 == 1:
            self.step.genInfo(" Found Unable to activate IPSec UDP Key Material for appliance and gms. ")
        else:
            raise AssertionError(" Not find Unable to activate IPSec UDP Key Material. ")
        
    
    
    
    
    
    
    
    
    
    
        
        
        
