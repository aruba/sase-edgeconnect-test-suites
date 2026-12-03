import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_03_custom_lan_label
]
class TestZTPCustomLanLabel(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28418 Zero Touch Provisioning_Add custom lan label, verify ZTP
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        lan_ipmask = self.params['vxa-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxa-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth1']
        nat = random.choice([True,False])
        self.lan_label = genRandomChar('alphabet', 8)
        self.gms_lan_labels.append(self.lan_label)
        self.cfg_deployment = [[['lan0',lan_ipmask,'','',self.lan_label]],[['wan0','','','','None','Allow All',nat]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','',self.lan_label]],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',nat]]]
        
    def configExtra(self):
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set('lan')
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.lan_label)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(3)
        
    def test_ZTPCustomLanLabel(self):
        self.gmsZeroTouchProvisioning()
