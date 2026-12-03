import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_14_wan_subnet_disable
]
class TestZTPWanSubnetDisable(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28473 Zero Touch Provisioning_Disable local WAN subnet and Apply
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        self.appliance = ApMgmGlobals.getApplianceByIndex('B')
        lan_ipmask = self.params['vxb-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxb-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth2']
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0','','','','None','Allow All',False]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False]]]
        
    def configurationWizardSubnet(self):
        self.step.genStep('Configuration Wizard Subnet')
        self.cw.be.checkbox(ui_name=self.cw.el_subnet['checkbox def_use_subnet'], section=self.cw_section).set(True)
        self.cw.be.checkbox(ui_name=self.cw.el_subnet['checkbox wan_subnet'], section=self.cw_section, num=2).set(False)
        self.cw.be.link(ui_name=self.cw.el_subnet['link next'],section=self.cw_section).click(3)
        
    def verifyExtra(self):
        self.step.genStep('Verify Subnet Sharing')
        subnet_rest = applianceGetBySp(RestURL.SYSTEM, self.appliance)
        self.step.genInfo('Subnet Sharing: %s WAN Subnets: %s' % (subnet_rest['auto_subnet']['self'], subnet_rest['auto_subnet']['add_local_wan']))
        assert_true(subnet_rest['auto_subnet']['self'])
        assert_false(subnet_rest['auto_subnet']['add_local_wan'])
        
    def test_ZTPWanSubnetDisable(self):
        self.gmsZeroTouchProvisioning()
