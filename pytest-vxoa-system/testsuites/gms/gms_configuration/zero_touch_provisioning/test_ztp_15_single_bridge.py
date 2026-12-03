import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_15_single_bridge
]
class TestZTPSingleBridge(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28405 Zero Touch Provisioning_Verify ZTP with Bridge Mode 
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button bridge']
        ipmask = self.params['vxa-wan0-ip'] + '/26'
        nexthop = self.params['wanem-eth1']
        nat = random.choice([True,False])
        self.cfg_deployment = [[['lan0','None',ipmask,'','None','Allow All',nat,'wan0',nexthop]]]
        self.exp_deployment = [[['lan0','None',ipmask,'','None','Allow All',nat,'wan0',nexthop]]]
        
    def test_ZTPSingleBridge(self):
        self.gmsZeroTouchProvisioning()
