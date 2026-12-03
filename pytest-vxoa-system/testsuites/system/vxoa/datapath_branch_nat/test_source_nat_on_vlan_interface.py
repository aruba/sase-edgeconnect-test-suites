import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_on_vlan_interface
]
class TestSourceNATOnVlanInterface(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53386：Enable NAT on vlan interface and verify that the traffic coming from the vlan interface is natted
    author: Roxanne
    bug: VXOA-48081

    """
    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.tgb_vlan = (lab_credentials.get('ip_2291'))
        self.lan_vlan = (lab_credentials.get('ip_2290'))
        self.src_subnet = self.tgb_vlan + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        self.vlan_id = 100
        self.use_nat_pool = True

        self.configureVlan()
        self.configureVlanOnTg()

    def test_source_nat_on_vlan_interface(self):
        self.systemVxoaBranchNatTemp()

    def configureVlan(self):
        self.step.genStep("Configure vlan for lan interface on appliance")
        self.spsessions[0].execute(("system router rtr1 ip  %s /24 nexthop 0.0.0.0 vlan 100") % self.lan_vlan)
        
    def configureVlanOnTg(self):
        self.step.genStep("Configure vlan 100 for eth1 interface on TG")
        self.tgb['tgsess'].execute('sudo modprobe 8021q')
        self.tgb['tgsess'].execute('lsmod | grep 8021q')
        self.tgb['tgsess'].execute('sudo vconfig add eth1 %s' % self.vlan_id)
        self.tgb['tgsess'].execute('ifconfig eth1.%s %s/24 up' % (self.vlan_id, self.tgb_vlan))
        self.tgb['tgsess'].execute('route add default gw %s eth1.%s' % (self.lan_vlan, self.vlan_id))

    def after(self):
        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.tb_para['ecvb-lan0-ip'])
        self.tgb['tgsess'].execute('route del default gw %s eth1.%s' % (self.lan_vlan, self.vlan_id))
        self.tgb['tgsess'].execute('sudo vconfig rem eth1.%s' % self.vlan_id)