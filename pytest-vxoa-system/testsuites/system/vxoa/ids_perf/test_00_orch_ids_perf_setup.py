import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ids_perf,
    pytest.mark.test_00_orch_ids_perf_setup
]
class Test00OrchIDSPerfSetup(SystemVxoaIDSPerfTemp, TestCase):
    """
    Setup base config for IDS Signature Validation testcases.
    VXOA-XXXXX Testcase to setup config for IDS Signature Validation tests
    author: lab_user
    """

    def init_sps(self):
        #self.spa = "a"
        #self.spb = "b"
        pass

    def init(self):
        self.tCli = TunnelsCli()

    def test_00_orch_ids_perf_setup(self):
        self.set_label()
        # Update deployment profile
        for sp in self.sps:
            self.update_deployment_profile(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)  # This is called to set labels, fwmodes and zones on interfaces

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

        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        # Create tunnels
        self.create_tunnels()

        # Enable SubnetSharing 
        self.step.genStep("Enable SubnetSharing")
        self.enableSubnetSharing(sps=self.sps, rtmap_to_subshare=self.rtmap_default, add_local_lan=True, add_local_wan=True)

        # Create security policies for IDS inspect
        self.step.genStep("Create security policies for IDS inspect")
        self.addSecurityPolicy(self.sps[0], src_zone="Default", dst_zone="Default", action="inspect",
                               priority=10)
        self.addSecurityPolicy(self.sps[1], src_zone="Default", dst_zone="Default", action="inspect",
                               priority=10)

        # TODO: Replace it with exact tunnel status check
        self.step.genStep("Verify expected number of tunnels are created")
        self.tCli.verifyTunnelsUpCount(self.sspsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                   passthroughinclude=False)

        # Enable IDS on Appliances
        self.step.genStep("Enable IDS on appliances from orchestrator")
        self.enable_ids_from_orch(self.sps)

        self.step.genStep("Verify that IDS is enabled on appliances")
        ids_status = self.is_ids_enabled_from_orch(self.sps)
        logging.info("ids_status is %s" % ids_status)
        for status, sp in zip(ids_status, self.sps):
            assert_true(status, 'IDS not enabled on %s' % sp['name'])

