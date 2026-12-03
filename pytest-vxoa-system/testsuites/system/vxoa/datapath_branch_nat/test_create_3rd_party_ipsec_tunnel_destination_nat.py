import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_3rd_party_ipsec_tunnel_destination_nat
]
class TestCreateThirdPartyIPSecTunnelAndDestinationNAT(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53415: Configure 3rd party ipsec tunnel with no-nat and destination NAT. Verify that source address is translated
    author: Roxanne
    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tgb1', 'tgc1'], 'full')
        self.tgb = self.tgs[0]
        self.tgc = self.tgs[1]

    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        self.dst_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip'] + '/32'

    def configNATPool(self, sp):
        pass

    def test_create_3rd_party_ipsec_tunnel_destination_nat(self):
        self.systemVxoaBranchNatTemp()

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spc_wan0 = self.tb_para['ecvc-wan0-ip']
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Create 3rd party ipsec tunnel')
        for i in range(2):
            local_ip = spb_wan0 if i == 0 else spc_wan0
            remote_ip = spc_wan0 if i == 0 else spb_wan0

            tunnel = {self.tunnel_names[i]: {"alias": self.tunnel_names[i], "mode": "ipsec_ip", "source": local_ip,
                         "destination": remote_ip, "peername": "", "admin": "up", "max_bw_auto": True,
                         "max_bw": 0, "nat_mode": "none", "ipsec_enable": True,
                         "ipsec": {"security": {"ah": {"algorithm": "sha1"}, "esp": {"algorithm": "aes256"}},
                                   "lifetime": 360, "lifebytes": 0, "pfs": True, "pfsgroup": "2", "ike_aalg": "sha1",
                                   "ike_ealg": "aes256", "ike_version": 1, "dhgroup": "2", "ike_lifetime": 1800,
                                   "dpd_delay": 10, "dpd_retry": 3, "id_type": "address", "id_str": "",
                                   "exchange_mode": "main", "ike_id_local": "", "ike_id_remote": ""},
                         "ipsec_arc_window": "1024", "presharedkey": lab_credentials.get('ipsec_psk')}}

            appliancePostBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, tunnel, self.sps[i])

        time.sleep(40)

        for i in range(2):
            assert_true(self.tCli.verifyTunnelUp(self.spsessions[i], self.tunnel_names[i]))

    def configureProtocals(self):
        self.step.genStep('Configure Route policy on appliance.')
        for i in range(2):
            deleteRoutePolicies(self.spsessions[i])
            self.spsessions[i].execute('route-map map1 10 match matchstr either_ip:%s' % self.dst_subnet)
            self.spsessions[i].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnel_names[i])
        time.sleep(3)

    def after(self):
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))