import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import pprint


pytestmark = [
    pytest.mark.keyrDis_1,
    pytest.mark.keyBGroup,
    pytest.mark.ipsec_key_rotation
]
class TestKeyRotate_b1_disableKeyRotation(GmsKeyRotateTemp, unittest.TestCase):
    """
    GMS-21217: Disable key rotation, check it is disabled.
    author: cindy chao
    """

    def init(self):
        #self.bonding_policy = 2
        self.overlay_name = "OTest"
        #self.sp2Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tgb1).group() + "::/64"
        #self.sp1Lan0_with_zero = re.search(r'\w+:\w+:\w+:\w+', self.tga1).group() + "::/64"

    def test_keyRotate_tc10_b1_disableKeyRotation(self):
        self.step.genStep(" Check ikeless rotation status before test. ")
        self.s1 = self.getKeyRotateStatus()  
        if self.s1 == False:
            self.enableKeyRotation()   
        self.step.genStep(" Get ikeless rotation value of new key id. ")            
        self.ikelessHistory1= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
        self.step.genInfo("  Get the key history Before disable key rotation.")
        self.step.genInfo(json.dumps(self.ikelessHistory1, indent=4))
        self.bnew = self.ikelessHistory1["newSeedId"]  
        self.step.genInfo(" New key before disable key rotation: %s" % self.bnew)
        self.step.genInfo("\n")
        
        self.step.genStep(" Disable key rotation.")
        self.disableKeyRotation()
        self.step.genStep(" Check ikeless rotation status is disabled. ")
        self.s1 = self.getKeyRotateStatus()  
        if self.s1 == False:
            self.step.genInfo(" Key rotation is disabled. ")   
        else:
            raise AssertionError(" Key rotation can not disable. ")
            
        self.step.genStep(" Get the key history After disable key rotation. ")
        self.ikelessHistory2= getGmsRestSession(GmsRestURL.IKELESSHISTORY)
        self.step.genInfo("  Get the key history after disable key rotation.")
        self.step.genInfo(json.dumps(self.ikelessHistory2, indent=4)) 
        self.anew = self.ikelessHistory2["newSeedId"]
        self.step.genInfo("\n")  
        self.step.genInfo(" Before and After, the new key id should be different. ")        
        if self.bnew != self.anew:
            self.step.genInfo(" Disable ikeless rotation test case is passed. Before and After, new key id are different.")
        else:
            raise AssertionError(" Can not disable ikeless rotation. Before and After, new key id are the same. ")

            
        




        
