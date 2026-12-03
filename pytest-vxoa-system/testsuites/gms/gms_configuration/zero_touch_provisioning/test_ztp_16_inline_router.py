import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_16_inline_router
]
class TestZTPInlineRouter(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28661 Zero Touch Provisioning_Verify ZTP with Inline Router Mode
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        self.appliance = ApMgmGlobals.getApplianceByIndex('B')
        lan_ipmask = self.params['vxb-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxb-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth2']
        nat = random.choice([True,False])
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0','','','','None','Allow All',nat]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',nat]]]
        
    def test_ZTPInlineRouter(self):
        self.gmsZeroTouchProvisioning()
