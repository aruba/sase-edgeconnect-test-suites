import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint


pytestmark = [
    pytest.mark.keyrC01,
    pytest.mark.keyCGroup,
    pytest.mark.ipsec_key_rotation
]
class TestKeyRotate_c20_simulateNew_orchestrator(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21225: Simulate new orchestrator, generate new key, push down appliance, tunnels are up
    author: cindy chao
    """

    def init(self):
        pass

    def test_keyRotate_tc18_c20_simulateNew_orchestrator(self):
        #self.remove_BIO_to_3appliance_All()
        #self.step.genInfo(" Wait 7 minutes to finish deleting the overlay. ")
        #time.sleep(420)
        #gms_cli = {'mgmt_addr': '<redacted-ip>', 'login': 'root', 'password': '<set-gms-root-password>'}
        #self.sess = session.Traffic_Generator(gms_cli)
        
        self.step.genInfo(" Login gms cli. ")
        gms_cli = {'mgmt_addr': self.gms_ip, 'login': 'root', 'password': self.gms_root_password}
        self.sess = session.Traffic_Generator(gms_cli)
        self.b1 = self.sess.execute('cd /root')
        self.step.genInfo(self.b1)
        self.step.genInfo(" Start the gmsdb init script. ")
        self.b1 = self.sess.execute('./gms_script.sh', timeout=300)
        #self.sess.close()
        
        
        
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
                
                
                
                
                
        #self.sess.close()
        
        
        
 

        
