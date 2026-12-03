import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_12_lan_subnet_disable
]
class TestZTPLanSubnetDisable(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28459 Zero Touch Provisioning_Disable local LAN subnet and Apply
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
        self.cw.be.checkbox(ui_name=self.cw.el_subnet['checkbox lan_subnet'], section=self.cw_section).set(False)
        self.cw.be.link(ui_name=self.cw.el_subnet['link next'],section=self.cw_section).click(3)
        
    def verifyExtra(self):
        self.step.genStep('Verify Subnet Sharing')
        subnet_rest = applianceGetBySp(RestURL.SYSTEM, self.appliance)
        self.step.genInfo('Subnet Sharing: %s LAN Subnets: %s' % (subnet_rest['auto_subnet']['self'], subnet_rest['auto_subnet']['add_local_lan']))
        assert_true(subnet_rest['auto_subnet']['self'])
        assert_false(subnet_rest['auto_subnet']['add_local_lan'])
        
    def test_ZTPLanSubnetDisable(self):
        self.gmsZeroTouchProvisioning()
