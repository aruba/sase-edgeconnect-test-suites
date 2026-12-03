import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint


pytestmark = [
    pytest.mark.keyr1Ena_1,
    pytest.mark.keyAGroup,
    pytest.mark.ipsec_key_rotation
]
class TestKeyRotate_a2_enableKeyRotation(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21208: Enable key rotation, check it is enabled.
    author: cindy chao
    Testbed: Tunnel Exception
    """

    def init(self):
        #self.bonding_policy = 2
        self.overlay_name = "OTest"
        #self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + "::/64"
        #self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + "::/64"

    def test_keyRotate_tc01_a2_enableKeyRotaton(self):
        self.remove_BIO_to_3appliance_All()
        self.step.genStep(" Check ikeless rotation status before test. ")
        self.s1 = self.getKeyRotateStatus()  
        
        if self.s1 == True:
            self.disableKeyRotation()  
        self.step.genStep(" Get ikeless rotation value of new key id. Before enable key rotation. ")            
        self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
        self.bnew = self.ikelessHistory1["newSeedId"]  
        self.step.genInfo(" New key before enable key rotation: %s" % self.bnew)
        self.step.genInfo("\n")
        self.step.genStep(" Enable key rotation.")
        self.enableKeyRotation()
        
        self.step.genStep(" Check ikeless rotation status is enabled. ")
        self.s1 = self.getKeyRotateStatus()  
        if self.s1 == True:
            self.step.genInfo(" Key rotation is enabled. ")   
        else:
            raise AssertionError(" Key rotation can not be enabled. ")        
        self.step.genStep(" Get ikeless rotation value of new key id. After enable key rotation. ")                       
        self.ikelessHistory2= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
        self.step.genInfo("  Get the key history after disable key rotation.")
        self.step.genInfo(json.dumps(self.ikelessHistory2, indent=4)) 
        self.anew = self.ikelessHistory2["newSeedId"]
        self.step.genInfo("\n")  
        self.step.genStep(" Before and After, the new key id should be different. ")        
        if self.bnew != self.anew:
            self.step.genInfo(" Enable ikeless rotation test case is passed. Before and After, new key id are different.")
        else:
            raise AssertionError(" Can not enable ikeless rotation. Before and After, new key id are the same. ")
       
                
                
