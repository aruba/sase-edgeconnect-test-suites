import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint
import lab_credentials


pytestmark = [
    pytest.mark.keyrC00,
    pytest.mark.keyCGroup,
    pytest.mark.ipsec_key_rotation,
    pytest.mark.skip()
]
class TestKeyRotate_c00_disableMgmt0(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21220: has new key, tunnels are up.
    login tg, inside tg, login ECVA, disable mgmt0, wait 50 minutes, new key is born, up ecva mgmt0.
    Tunnels are up, all appliances have the same active and new keys. 
    author: cindy chao
    """

    def init(self):
        pass

    def test_keyRotate_tc13_c00_disableMgmt0(self):
        self.remove_BIO_to_3appliance_All()
        self.step.genStep(" ***************************** ")
        self.step.genStep(" Config ipsec key one hour. ")
        self.step.genStep(" ***************************** ")
        self.enableKeyRotation()
        self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
        self.step.genInfo(" Get key rotation active key and other values. ")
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
            raise AssertionError(" There should be a new KEY generated. But new key is not generated. ")

            
        self.step.genStep(" Modify overlay wan port primary have MPLS1 and INET1. ")    
        self.modify_overlay()
        self.step.genStep(" Apply interface labels on appliances.")
        self.assignLabelOnInterface(0, "wan0", self.mpls1_id)   
        self.assignLabelOnInterface(0, "wan1", self.inet1_id)
        self.assignLabelOnInterface(1, "wan0", self.mpls1_id)
        self.assignLabelOnInterface(1, "wan1", self.inet1_id)
        self.assignLabelOnInterface(2, "wan0", self.mpls1_id)
        self.assignLabelOnInterface(2, "wan1", self.inet1_id)
        time.sleep(60)
        
        self.step.genStep(" apply RealTime overlay to appliances. ")
        self.apply_BIO_to_3appliance(1)
        
        self.step.genStep(" Make sure all tunnels are up. ")
        self.check_appliance_tunnel(0) 
        self.check_appliance_tunnel(1)
        self.check_appliance_tunnel(2)
        
        self.step.genStep(" Active and new key are the same key. ")
        isworking = 0
        for x in range(90):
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
            
        self.step.genStep(" All appliances new seed and active seed are True. ")
        gotall = 0
        for y in range(180):
            self.appA_hasActiveSeed, self.appA_hasNewSeed, self.appA_detail, self.appB_hasActiveSeed, self.appB_hasNewSeed, self.appB_detail, self.appC_hasActiveSeed, self.appC_hasNewSeed, self.appC_detail = self.get_ikeless_status()
            self.step.genInfo('self.appA_hasActiveSeed : %s' % self.appA_hasActiveSeed)
            self.step.genInfo("self.appA_hasNewSeed : %s" % self.appA_hasNewSeed)
            self.step.genInfo("self.appA_detail : %s" % self.appA_detail)
        
            self.step.genInfo('self.appB_hasActiveSeed : %s' % self.appB_hasActiveSeed)
            self.step.genInfo("self.appB_hasNewSeed : %s" % self.appB_hasNewSeed)
            self.step.genInfo("self.appB_detail : %s" % self.appB_detail)        
        
            self.step.genInfo('self.appC_hasActiveSeed : %s' % self.appC_hasActiveSeed)
            self.step.genInfo("self.appC_hasNewSeed : %s" % self.appC_hasNewSeed)
            self.step.genInfo("self.appC_detail : %s" % self.appC_detail)    

            if self.appA_hasNewSeed == True and self.appB_hasNewSeed == True and self.appC_hasNewSeed == True \
            and self.appA_hasActiveSeed == True and self.appB_hasActiveSeed == True and self.appC_hasActiveSeed== True:
                self.step.genInfo(" Each appliance has new key. ")
                gotall = 1
                break
            else:
                self.step.genInfo("Loop number : %s" % y)
                time.sleep(5)
        if gotall == 0:
            raise AssertionError(" One or more appliance key is not active or no new key there. ")
        
        ##########################################
        self.step.genStep(" Inside TG, change ecva mgmt0 to be unreachable")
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
        #NEED to verify mgmt0 is really shutdown
        self.step.genInfo(" Check ecva mgmt0 is shut and is not reachable. ")
        self.ecva_serial = "00-1B-BC-09-B5-C1"
        time.sleep(20)
        
        self.ecva_serial = "00-1B-BC-09-B5-C1"
        for a in range(120):  
            apps = getGmsRestSession(GmsRestURL.APPLIANCE)
            self.ecva_state = [x for x in apps if x["serial"] == self.ecva_serial][0]["state"]
            self.step.genInfo(" self.ecva_state : %s " % self.ecva_state)
            if self.ecva_state == 2:
                self.step.genInfo("inside if 2 ecva state: %s" % self.ecva_state)
                break
            else:
                self.step.genInfo("inside if 1 ecva state: %s" % self.ecva_state)
                self.step.genInfo(" loop : %s" % a)
                time.sleep(10)
        
        ##########################################
        
        self.step.genStep(" Wait 50 minutes for next new key. ")
        time.sleep(3000)
        ##########################################
                
        self.step.genStep(" Check new key is born after 1 hour. ")
        isworking = 0
        for x in range(1200):
            time.sleep(1)
            self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
            self.step.genInfo(" Get key rotation active key stuff. ")
            self.step.genInfo(json.dumps(self.ikelessHistory1, indent=4))
            for key in list(self.ikelessHistory1.keys()):
                if key == "activeSeedId":
                    activeId_3 = self.ikelessHistory1[key]
                    self.step.genInfo("activeId_3 : %s" % activeId_3)
                    continue
                if key == "newSeedId":
                    newId_3 = self.ikelessHistory1[key]
                    self.step.genInfo("newId_3 : %s" % newId_3)
                    continue
                if key == "previousActiveSeedId":
                    pre_activeId_3 = self.ikelessHistory1[key]
                    self.step.genInfo("pre_activeId_3 : %s" % pre_activeId_3)        
                    continue
                
            if activeId_3 != newId_3:
                self.step.genInfo(" newId_3 new key is born .")
                isworking = 1
                break
            else:
                self.step.genInfo (" newId_3 new key is not born. ")
                
        if isworking == 0:
            raise AssertionError(" activeId_3 and newId_3 should not be the same. ")         
       
        ################################################
        self.step.genStep(" After new key is born, wait another 15 minutes, new key push down to other appliance, then enable ecva mgmt0. ")
        time.sleep(900)
        
        ################################################
        self.step.genStep(" Inside TG, login ECVA to config ecva mgmt0 original ip address")
        self.a1 = self.tgs[0]['tgsess'].execute("exit", timeout=60)
        self.step.genInfo(self.a1)
        #self.tgs[0].close()
        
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
        for a in range(120):  
            apps = getGmsRestSession(GmsRestURL.APPLIANCE)
            self.ecva_state = [x for x in apps if x["serial"] == self.ecva_serial][0]["state"]
            self.step.genInfo(" self.ecva_state : %s " % self.ecva_state)
            if self.ecva_state == 1:
                self.step.genInfo("inside if 1 ecva state: %s" % self.ecva_state)
                break
            else:
                self.step.genInfo("inside if 2 ecva state: %s" % self.ecva_state)
                self.step.genInfo(" loop : %s" % a)
                time.sleep(10)        
        
        ##########################################
               
        time.sleep(60)
        self.step.genStep(" Regain ecva ssh handler after no shut mgmt0 ")
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.a = self.spsessions[0].execute('show version')
        self.step.genInfo(self.a)
        
        self.step.genStep(" Make sure all tunnels are up. ")
        self.check_appliance_tunnel(0) 
        self.check_appliance_tunnel(1)
        self.check_appliance_tunnel(2) 
        
        self.step.genStep("After UP mgmt0, key push down to all appliances, new and active seeds are True. ")        
        gotall = 0
        for y in range(600):
            self.appA_hasActiveSeed, self.appA_hasNewSeed, self.appA_detail, self.appB_hasActiveSeed, self.appB_hasNewSeed, self.appB_detail, self.appC_hasActiveSeed, self.appC_hasNewSeed, self.appC_detail = self.get_ikeless_status()
            self.step.genInfo('self.appA_hasActiveSeed : %s' % self.appA_hasActiveSeed)
            self.step.genInfo("self.appA_hasNewSeed : %s" % self.appA_hasNewSeed)
            self.step.genInfo("self.appA_detail : %s" % self.appA_detail)
        
            self.step.genInfo('self.appB_hasActiveSeed : %s' % self.appB_hasActiveSeed)
            self.step.genInfo("self.appB_hasNewSeed : %s" % self.appB_hasNewSeed)
            self.step.genInfo("self.appB_detail : %s" % self.appB_detail)        
        
            self.step.genInfo('self.appC_hasActiveSeed : %s' % self.appC_hasActiveSeed)
            self.step.genInfo("self.appC_hasNewSeed : %s" % self.appC_hasNewSeed)
            self.step.genInfo("self.appC_detail : %s" % self.appC_detail)    

            if self.appA_hasNewSeed == True and self.appB_hasNewSeed == True and self.appC_hasNewSeed == True \
            and self.appA_hasActiveSeed == True and self.appB_hasActiveSeed == True and self.appC_hasActiveSeed== True:
                self.step.genInfo(" Each appliance has new key. ")
                gotall = 1
                break
            else:
                self.step.genInfo("Loop number : %s" % y)
                time.sleep(5)
        if gotall == 0:
            raise AssertionError(" One or more appliance key is not active or no new key there. ")    
    
        
        self.step.genStep("After UP mgmt0, in gms, active and new key are the same key. ")
        isworking = 0
        for x in range(90):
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
        
        
        
        
        

        
 

        
