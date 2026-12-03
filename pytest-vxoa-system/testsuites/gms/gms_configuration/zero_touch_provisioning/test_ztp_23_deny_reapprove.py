import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_23_deny_reapprove
]
class TestZTPDenyReapprove(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28475 Zero Touch Provisioning_First Deny the appliance, re-approve the appliance using ZTP
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        lan_ipmask = self.params['vxa-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxa-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth1']
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0','','','','None','Allow All',False]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False]]]
        
    def approveAppliance(self):
        self.step.genStep('Deny Appliance')
        self.menu.open(self.da.menu_nav[0], self.da.menu_nav[1])
        time.sleep(10)
        self.step.genInfo('Discovered Appliance: %s' % self.da.tb.data())
        self.da.be.inputbox(ui_name=self.da.el['inputbox def_search'], ignore_hidden=True).set(self.serial)
        self.da.tb.select(row=1, column=self.da.el['table deny'], click=3)
        self.da.be.button(ui_name=self.da.el['button deny'], section=self.da.el['section deny']).click(5)
        self.da.be.text(ui_name=self.da.el['text show_deny']).click(1)
        self.step.genStep('Re-approve Appliance')
        self.da.tb.select(row=1, column=self.da.el['table approve'], click=10)
        
    def test_ZTPDenyReapprove(self):
        self.gmsZeroTouchProvisioning()
