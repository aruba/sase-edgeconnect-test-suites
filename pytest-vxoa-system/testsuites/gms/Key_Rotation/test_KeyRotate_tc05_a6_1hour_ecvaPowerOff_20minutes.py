import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint


pytestmark = [
    pytest.mark.keyrECVAPowerOff,
    pytest.mark.keyAGroup,
    pytest.mark.ipsec_key_rotation,
    pytest.mark.skip()
]
class TestKeyRotate_a6_1hour_ecvaPowerOff_20minutes(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21212: Config key rotation to 1 hour, after tunnels up, check one hour, Poweroff ECVA, new key is generated.
    Wait 50 minutes, powerup ECVA after another 20 minutes wait, new key born, check active key should be same as new key, tunnels are up.
    author: cindy chao
    """

    def init(self):
        pass
        #self.overlay_name = "OTest"
        #self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + "::/64"
        #self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + "::/64"

    def test_keyRotate_tc05_a6_1hour_ecvaPowerOff_20minutes(self):
        self.remove_BIO_to_3appliance_All()   
        self.step.genStep(" Config ipsec key one hour. ")
        self.enableKeyRotation() 
        
        self.step.genStep(" New key and active key should be different because enable key rotation will generate a new key. ")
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
        time.sleep(60)

        self.step.genStep(" RealTime overlay applies on 3 appliances, check tunnels are up. ")
        self.apply_BIO_to_3appliance("1")   
        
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

        self.step.genStep(" New key just born and push down to all appliances. Active key and new key should be the same. ")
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



        
        self.step.genStep(" Wait 50 minutes for next new key. ")
        time.sleep(3000)
        self.step.genStep(" Power off ECVA. ")
        self.vmware_sess.execute("vim-cmd vmsvc/power.off %s" % self.ecva_vid)
        time.sleep(30)
        self.off = self.vmware_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.ecva_vid)
        self.m1 = re.search(r'Powered off', self.off)
        if self.m1 != None:
            self.step.genInfo("VM is powered off. ")
        else:
            raise AssertionError("VM is not powered off. ")
            
            
        self.step.genStep(" Check new key is born after 1 hour. ")
        isworking = 0
        for x in range(900):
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
       
        self.step.genStep(" Wait another 20 minutes after new key is born. Purpose is let gms push key to other appliances first. \
        When ecva is up, gms will push key to ecva. ")
        time.sleep(1200)
       
        self.step.genStep(" ECVA power UP after another 20 minutes wait. ")
        self.vmware_sess.execute("vim-cmd vmsvc/power.on %s" % self.ecva_vid)
        time.sleep(120)
        output = self.vmware_sess.execute("vim-cmd vmsvc/power.getstate %s" % self.ecva_vid)
        self.step.genInfo("VM guest state is : %s" % output)      
        self.m1 = re.search(r'Powered on', output)
        if self.m1 != None:
            self.step.genInfo("VM is powered up. ")
        else:
            raise AssertionError(" VM can not powered up. ")
            
        # regain ecva handle
        self.spsessions[0].close()
        for a in range(10):
            self.spsessions[0] = ApplianceSession(self.sps[0])      
            if self.spsessions[0] != None:
                self.step.genInfo("loop number: %s" % a)
                break
            else:
                time.sleep(10)            
        #self.spsessions[0] = ApplianceSession(self.sps[0])        
        self.step.genStep(" Check tunnels are all up after ecva is up. ")
        self.check_appliance_tunnel(0) 
        self.check_appliance_tunnel(1)
        self.check_appliance_tunnel(2)      
    
        self.step.genStep(" Check after ecva up. New key just born and push down to all appliances. Active key and new key should be the same. ")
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
    
    
        self.step.genStep(" Check again after ecva up. Active and new key are the same key. ")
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
    
    
    
    
    
    

        
        
        
        
        
        
