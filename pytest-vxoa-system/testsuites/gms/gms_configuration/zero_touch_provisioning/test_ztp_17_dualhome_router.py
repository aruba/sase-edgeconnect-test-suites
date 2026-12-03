import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_17_dualhome_router
]
class TestZTPDualHomeRouter(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28663 Zero Touch Provisioning_Verify ZTP with Dual Home Router Mode
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        lan_ipmask = self.params['vxa-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxa-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth1']
        lan_nexthop = self.params['tga-eth1']
        self.cfg_deployment = [[],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False],['lan0',lan_ipmask,'',lan_nexthop,'None','Allow All',False]]]
        self.exp_deployment = [[],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False],['lan0',lan_ipmask,'',lan_nexthop,'None','Allow All',False]]]
        
    def test_ZTPDualHomeRouter(self):
        self.gmsZeroTouchProvisioning()
