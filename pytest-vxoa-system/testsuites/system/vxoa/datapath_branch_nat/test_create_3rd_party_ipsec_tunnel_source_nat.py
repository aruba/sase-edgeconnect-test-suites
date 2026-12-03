import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_3rd_party_ipsec_tunnel_source_nat,
    pytest.mark.datapath_branch_nat_mini
]
class TestCreateThirdPartyIPSecTunnelAndSourceNAT(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53379:Configure 3rd party ipsec tunnel with no-nat and source NAT. Verify that source address is translated
    author: Roxanne
    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tgb1', 'tgc1'], 'full')
        self.tgb = self.tgs[0]  # Traffic Client B
        self.tgc = self.tgs[1]  # Traffic Server C

    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tgc['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_create_3rd_party_ipsec_tunnel_source_nat(self):
        self.systemVxoaBranchNatTemp()

    def createTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Create 3rd party ipsec tunnel')
        pt_tunnel = "b2vr1"
        tunnel = {pt_tunnel: {"alias": pt_tunnel, "mode": "ipsec_ip", "source": self.tb_para['ecvb-wan0-ip'],
                          "destination": self.tb_para['VR1-eth0'], "peername": "", "admin": "up", "max_bw_auto": True,
                          "max_bw": 0, "nat_mode": "none", "ipsec_enable": True,
                          "ipsec": {"security": {"ah": {"algorithm": "sha1"}, "esp": {"algorithm": "aes256"}},
                                    "lifetime": 360, "lifebytes": 0, "pfs": True, "pfsgroup": "2", "ike_aalg": "sha1",
                                    "ike_ealg": "aes256", "ike_version": 1, "dhgroup": "2", "ike_lifetime": 1800,
                                    "dpd_delay": 10, "dpd_retry": 3, "id_type": "address", "id_str": "",
                                    "exchange_mode": "main", "ike_id_local": "", "ike_id_remote": ""},
                          "ipsec_arc_window": "1024", "presharedkey": lab_credentials.get('ipsec_psk')}}
        self.step.genInfo(tunnel)
        appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[0])
        time.sleep(40)
        assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], pt_tunnel))

        self.tunnel_names = [pt_tunnel]

    def configureProtocals(self):
        self.step.genStep('Configure Route policy on appliance.')
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute('route-map map1 10 match matchstr either_ip:%s' % self.trans_src)
        self.spsessions[0].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnel_names[0])
        time.sleep(3)

    def after(self):
        deleteRoutePolicies(self.spsessions[0])