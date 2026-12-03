import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_00_bfd_setup
]
class Test00VrfBfdSetup(SystemVxoaVrfBfdTemp, TestCase):
    """
    Setup base config for bfd testcases.
    VXOA-XXXXX Testcase to setup base config for bfd testcases 
    author: lab_user
    """

    def init(self):
        self.tCli = TunnelsCli()

    def test_00_bfd_setup(self):
        self.add_segments()  # Enable segmentation, delete existing segments, and add new segments
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.set_label()
        for sp in self.sps:
            self.update_deployment_profile_vrf(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], vrfs=self.vrfs[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        primary_intfs = ['wan0']
        sp1_intfs = self.interfaces[self.sp1['name']]
        wan0_idx = sp1_intfs.index('wan0')
        wan0_label = self.labels[self.sp1['name']][wan0_idx]
        pri_label_ids = self.get_label_ids(labels=[wan0_label])
        bkp_label_ids = []
        lbo_pri_label_ids = []
        lbo_bkp_label_ids = []
        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": pri_label_ids, "backup": bkp_label_ids},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": lbo_pri_label_ids, "backup": lbo_bkp_label_ids}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])

        self.step.genStep("Create/update redistribution map to associate with Default and Red vrf. Allow any source protocol including ospf and bgp.")
        for sp in self.sps:
            for rtmap in [self.rtmap_default, self.rtmap_red]:
                self.add_redistribution_map(sp, rtmap, map_type="subshare-out", prio="10", src_proto='any', action='permit')

        self.step.genStep("Enable SubnetSharing for vrf %s and %s" % (self.default_vrf, self.red_vrf))
        for vrf, rtmap in zip([self.default_vrf, self.red_vrf], [self.rtmap_default, self.rtmap_red]):
            self.enable_subnet_sharing_per_vrf(sps=self.sps, vrf=vrf, rtmap_to_subsh=rtmap)

        # Configure loopback interfaces on appliances
        self.step.genStep("Configure loopback interfaces on appliances")
        for i, vrf in enumerate([self.default_vrf, self.red_vrf]):
            lbk_name = "lo%s" % i
            ip = eval("self.sp1_lo%s_ip" % i)
            self.config_loopback_on_sp(self.sp1, loopback_name=lbk_name, ip=ip, mask=32, vrf=vrf)

        # Configure loopback interfaces on VRs
        self.step.genStep("Configure loopback interfaces on VRs")
        for i in range(len(self.vrs)):
            self.disable_vr_paging(self.vrs[i]["vr_sess"])
            for j in range(5):
                self.config_loopback_on_vr(self.vrs[i]['vr_sess'], lback_name="lo%s" %j, lback_ip=self.vr_lbk_ips[j][i])

        # Create route map to associate with different segments and oruting protocols
        self.step.genStep("Create route maps to associate with different segments and routing protocols")
        rtmaps = {self.rtmap_default: [[10, "any", "permit"]],
                  self.rtmap_red: [[10, "any", "permit"]],
                  self.rtmap_blue: [[10, "any", "permit"]]}
        for rtmap in rtmaps:
                prio = rtmaps[rtmap][0][0]
                src_proto = rtmaps[rtmap][0][1]
                action = rtmaps[rtmap][0][2]
                self.add_redistribution_map(self.sp1, rtmap, map_type="subshare-out", prio=prio, src_proto=src_proto,
                                            action=action)
        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.blue_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.blue_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")

