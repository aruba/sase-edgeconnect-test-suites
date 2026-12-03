import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_01_lan_label
]
class TestZTPLanLabel(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28413 Zero Touch Provisioning_Verify ZTP with lan labels on deployment page 
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        lan_ipmask = self.params['vxa-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxa-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth1']
        nat = random.choice([True,False])
        lan_label = random.choice(self.gms_lan_labels)
        self.cfg_deployment = [[['lan0',lan_ipmask,'','',lan_label]],[['wan0','','','','None','Allow All',nat]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','',lan_label]],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',nat]]]
        
    def test_ZTPLanLabel(self):
        self.gmsZeroTouchProvisioning()
