import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_00_vrf_aa_static_route_subsh_setup
]
class Test00VrfAaStaticRouteSubshSetup(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Setup base config for vrf support for static route and subnet sharing testcases.
    VXOA-56415 Testcase to setup base config for vrf support for static routes and subnet sharing feature test
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.tCli = TunnelsCli()

    def test_00_vrf_aa_static_route_subsh_setup(self):
        for spsession in self.spsessions:
            spsession.execute("tunbug 7700")
            spsession.execute("tunbug 7706")
            spsession.execute("tunbug 7705")
        self.add_segments()  # Enable segmentation, delete existing segments, and add new segments
        self.set_label()
        for sp in self.sps:
            self.update_deployment_profile_vrf(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], vrfs=self.vrfs[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        primary_intfs = ['wan0', 'wan1']
        sp1_intfs = self.interfaces[self.sp1['name']]
        wan0_idx = sp1_intfs.index('wan0')
        wan1_idx = sp1_intfs.index('wan1')
        wan0_label = self.labels[self.sp1['name']][wan0_idx]
        wan1_label = self.labels[self.sp1['name']][wan1_idx]
        pri_label_ids = self.get_label_ids(labels=[wan0_label, wan1_label])
        bkp_label_ids = []
        lbo_pri_label_ids = [pri_label_ids[1]]
        lbo_bkp_label_ids = []
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": pri_label_ids, "backup": bkp_label_ids},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": lbo_pri_label_ids, "backup": lbo_bkp_label_ids}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])

        # Configure loopback interfaces on appliances
        self.step.genStep("Configure loopback interfaces on appliances")
        for i, vrf in enumerate([self.default_vrf, self.red_vrf, self.blue_vrf]):
            lbk_name = "lo%s" % i
            ip = eval("self.sp1_lo%s_ip" % i)
            self.config_loopback_on_sp(self.sp1, loopback_name=lbk_name, ip=ip, mask=32, vrf=vrf)

        # Configure loopback interfaces on VRs
        self.step.genStep("Configure loopback interfaces on VRs")
        for i in range(len(self.vrs)):
            self.disable_vr_paging(self.vrs[i]["vr_sess"])
            for j in range(5):
                self.config_loopback_on_vr(self.vrs[i]['vr_sess'], lback_name="lo%s" %j, lback_ip=self.vr_lbk_ips[j][i])

        self.step.genStep("Verify expected number of tunnels are created")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                   passthroughinclude=False)

        self.step.genStep("Remove any stale ospf and bgp processes from VRs")
        for i in range(3):
            self.unconfig_ospf_vr(self.vrs[i]['vr_sess'])
            self.unconfig_bgp_on_vr(self.vrs[i]['vr_sess'])