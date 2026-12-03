import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_02_wan_label
]
class TestZTPWanLabel(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28416 Zero Touch Provisioning_Verify ZTP with wan labels on deployment page
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        self.appliance = ApMgmGlobals.getApplianceByIndex('B')
        lan_ipmask = self.params['vxb-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxb-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth2']
        nat = random.choice([True,False])
        wan_label = random.choice(self.gms_wan_labels)
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0','','','',wan_label,'Allow All',nat]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0',wan_ipmask,'',wan_nexthop,wan_label,'Allow All',nat]]]
        
    def test_ZTPWanLabel(self):
        self.gmsZeroTouchProvisioning()
