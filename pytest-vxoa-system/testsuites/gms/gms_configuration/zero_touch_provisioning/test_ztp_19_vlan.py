import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_19_vlan
]
class TestZTPVLAN(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28676 Zero Touch Provisioning_Verify ZTP with VLAN in the deployment page
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        lan_ipmask = self.params['vxa-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxa-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth1']
        lan_vlan = str(random.randint(1000,2000))
        wan_vlan = str(random.randint(3000,4000))
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        prefix2 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        lan_ipmask2 = "%s.10/24" % prefix1
        wan_ipmask2 = "%s.10/24" % prefix2
        wan_nexthop2 = "%s.1" % prefix2
        
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None'],
                                ['lan0',lan_ipmask2,lan_vlan,'','None']],
                               [['wan0','','','','None','Allow All',False],
                                ['wan0',wan_ipmask2,wan_vlan,wan_nexthop2,'None','Allow All',False]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None'],
                                ['lan0',lan_ipmask2,lan_vlan,'','None']],
                               [['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False],
                                ['wan0',wan_ipmask2,wan_vlan,wan_nexthop2,'None','Allow All',False]]]
        
    def test_ZTPVLAN(self):
        self.gmsZeroTouchProvisioning()
