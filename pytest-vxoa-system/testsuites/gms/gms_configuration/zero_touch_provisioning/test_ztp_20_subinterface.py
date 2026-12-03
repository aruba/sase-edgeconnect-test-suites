import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_20_subinterface
]
class TestZTPSubInterface(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28677 Zero Touch Provisioning_Verify ZTP with sub interface in the deployment page
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        self.appliance = ApMgmGlobals.getApplianceByIndex('B')
        lan_ipmask = self.params['vxb-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxb-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth2']
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        prefix2 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        lan_ipmask2 = "%s.10/24" % prefix1
        wan_ipmask2 = "%s.10/24" % prefix2
        wan_nexthop2 = "%s.1" % prefix2
        
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None'],
                                ['lan0',lan_ipmask2,'','','None']],
                               [['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False],
                                ['wan0',wan_ipmask2,'',wan_nexthop2,'None','Allow All',False]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None'],
                                ['lan0',lan_ipmask2,'','','None']],
                               [['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False],
                                ['wan0',wan_ipmask2,'',wan_nexthop2,'None','Allow All',False]]]
        
    def test_ZTPSubInterface(self):
        self.gmsZeroTouchProvisioning()
