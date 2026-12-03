import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.cli_dependency import *
from api.common.appliancecli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ids_perf,
    pytest.mark.test_00_ids_perf_setup
]
class Test00IDSPerfSetup(SystemVxoaIDSPerfTemp, TestCase):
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

    def test_00_ids_perf_setup(self):
        self.connect_spirent_to_tb()
        self.step.genStep("Create interface labels on appliances")
        for sp in self.sps:
            self.set_label_sp(sp)
        # Update deployment profile
        for sp in self.sps:
            self.update_deployment_profile(sp, interfaces=self.interfaces[sp['name']], label_update=True,
                                               labels=self.labels[sp['name']], zone_update=True, zones=self.zones,
                                               fwmode_update=True, fwmodes=self.fwmodes)  # This is called to set labels, fwmodes and zones on interfaces

        # Enable IDS on Appliances
        self.step.genStep("Enable IDS on appliances using appliance CLI")
        for spsession in self.sspsessions:
            self.enable_ids_with_sp_cli(spsession)

        self.step.genStep("Verify that IDS is enabled on appliances")
        for spsession in self.sspsessions:
            status = self.is_ids_enabled(spsession)
            assert_true(status, 'IDS not enabled on %s' % spsession.hostname)

        # Create tunnels
        self.step.genStep("Create tunnel")
        self.create_tunnels()

        # Enable SubnetSharing 
        self.step.genStep("Enable SubnetSharing")
        self.enableSubnetSharing(sps=self.sps, rtmap_to_subshare=self.rtmap_default, add_local_lan=True, add_local_wan=True)

        # Add Route Policy to point to underlay tunnel created above
        self.addRoutePolicy(sps=self.sps)

        # Create security policies for IDS inspect
        self.step.genStep("Create security policies for IDS inspect")
        self.addSecurityPolicy(self.sps[0], src_zone="Default", dst_zone="Default", action="inspect",
                               priority=10)
        self.addSecurityPolicy(self.sps[1], src_zone="Default", dst_zone="Default", action="inspect",
                               priority=10)

        self.step.genStep("Verify tunnel %s is up" % self.tunnel_name)
        for spsession in self.sspsessions:
            tunnel_state = self.tCli.verifyTunnelUp(spsession, self.tunnel_name)
            assert_true(tunnel_state, "Tunnel %s not up on %s" % (self.tunnel_name, spsession.hostname))

        self.step.genStep("Copy latest rules into the appliance")
        self.copy_latest_rules(self.sspsessions[0])

        self.step.genStep("Reboot appliance %s" % self.sps[0]['name'])
        rebootApp(self.sspsessions[0])

