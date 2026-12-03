import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_nat_on_pt_on_appliance_with_no_encap
]
class TestEnableNatOnPTOnApplianceWithNoEncap(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53382:Enable nat on passthrough tunnel on appliance with no-encap;
    Also configure new NAT rule for source translation. Verify the source is translated
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_enable_nat_on_pt_on_appliance_with_no_encap(self):
        self.systemVxoaBranchNatTemp()

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spa_wan0 = self.tb_para['ecva-wan0-ip']
        deleteTunnel(self.spsessions)
        self.step.genStep('Enable nat on passthrough tunnel on appliance with no-encap.')
        self.tunnel_names = ['pt', 'pt']
        for i in range(2):
            local_ip = spb_wan0 if i == 0 else spa_wan0
            remote_ip = spa_wan0 if i == 0 else spb_wan0
            self.spsessions[i].execute(
            'interface tunnel pt create %s %s 100 auto no_encap' % (local_ip, remote_ip))
            self.spsessions[i].execute("interface tunnel pt admin up")
            self.spsessions[i].execute('interface tunnel pt nat-mode snat')

    def configureProtocals(self):
        self.step.genStep('Configure Route policy on appliance.')
        for i in range(2):
            deleteRoutePolicies(self.spsessions[i])
            self.spsessions[i].execute('route-map map1 10 match matchstr either_ip:%s' % self.trans_src)
            self.spsessions[i].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnel_names[i])
        time.sleep(3)

    def after(self):
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))




