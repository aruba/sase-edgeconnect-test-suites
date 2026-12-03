import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_04_custom_wan_label
]
class TestZTPCustomWanLabel(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28419 Zero Touch Provisioning_Add custom wan label, verify ZTP
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        self.appliance = ApMgmGlobals.getApplianceByIndex('B')
        lan_ipmask = self.params['vxb-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxb-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth2']
        nat = random.choice([True,False])
        self.wan_label = genRandomChar('alphabet', 8)
        self.gms_wan_labels.append(self.wan_label)
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0','','','',self.wan_label,'Allow All',nat]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0',wan_ipmask,'',wan_nexthop,self.wan_label,'Allow All',nat]]]
        
    def configExtra(self):
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set('wan')
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.wan_label)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(3)
        
    def test_ZTPCustomWanLabel(self):
        self.gmsZeroTouchProvisioning()
