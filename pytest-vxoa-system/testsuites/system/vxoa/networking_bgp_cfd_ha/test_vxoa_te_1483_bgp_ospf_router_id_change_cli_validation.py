import lab_credentials
import random
import re

import pytest

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.test_vxoa_te_1483_bgp_ospf_router_id_change_cli_validation,
    pytest.mark.bgp_cfd_ha
]
class test_vxoa_te_1483_bgp_ospf_router_id_change_cli_validation(TestCase):
    '''
    TE-1483: Automation for VXOA-82751 OSPF router ID not changing on CLI
    VXOA-82751: OSPF router ID not changing on CLI

    testbed =  autovrf2
    suite name: py3_VXOA_BGP_CFD_HA
    Steps:
    1. Disable BGP and OSPF on appliance and change the router id using ospf router_id <id>.
    2. Enable BGP and OSPF
    3. Verify if router id is changed for both BGP and OSPF using "show ospf summary" and "show bgp summary" commands
    4. Verify router id in show running config.
    5. Repeat same steps for BGP router id change using bgp router_id <id> command.
    6. Clear BGP and OSPF configuration on Appliance

    author:  Daneswari
    '''

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        sps = GmsTestGlobals.getTestbed().SPs()
        self.spsession = ApplianceSession(sps[0])

    def test_vxoa_te_1483_ospf_router_id_change_cli_validation(self):
        self.step.genStep("Change router id for OSPF and verify it got changed for both BGP anf OSPF")
        router_id_list = [(lab_credentials.get('ip_0448')), (lab_credentials.get('ip_0221')), (lab_credentials.get('ip_0385')), (lab_credentials.get('ip_0267'))]
        self.router_id = random.choice(router_id_list)  # To ensure different router id each time
        self.verify_change_router_id(self.router_id, bgp_ospf="ospf")

    def test_vxoa_te_1483_bgp_router_id_change_cli_validation(self):
        self.step.genStep("Change router id for BGP and verify it got changed for both BGP anf OSPF")
        router_id_list = [(lab_credentials.get('ip_0135')), (lab_credentials.get('ip_0149')), (lab_credentials.get('ip_0168')), (lab_credentials.get('ip_0013')), (lab_credentials.get('ip_0120'))]
        self.router_id = random.choice(router_id_list)
        self.verify_change_router_id(self.router_id, bgp_ospf="bgp")
    def verify_change_router_id(self, router_id, bgp_ospf="bgp"):
        self.step.genStep("Disable BGP and OSPF on appliance and change the router id then enable BGP and OSPF")
        commands = ["configure terminal","ospf disable", "bgp disable", f"{bgp_ospf} router-id {router_id}", "ospf enable", "bgp enable", "exit"]
        for cmd in commands:
            self.spsession.execute(cmd)

        self.step.genStep("Verify if router id is changed or not")

        sh_run_config = self.spsession.execute("show running-config")

        sh_config_bgp_router_ids = re.search("bgp.*router-id\s+(.*)", sh_run_config)
        sh_config_ospf_router_ids = re.search("ospf.*router-id\s+(.*)", sh_run_config)

        assert_true(sh_config_bgp_router_ids, "Unable to find BGP Router ID in show running config, router id not changed")
        assert_true(sh_config_ospf_router_ids, "Unable to find OSPF Router ID in show running config, router id not changed")

        sh_config_bgp_router_ids = sh_config_bgp_router_ids.group()
        sh_config_ospf_router_ids = sh_config_ospf_router_ids.group()

        self.step.genInfo(f"Router IDs in show running config for both BGP and OSPF\n{sh_config_ospf_router_ids}\n{sh_config_bgp_router_ids}")

        assert_true(router_id in sh_config_bgp_router_ids, f"bgp router id not changed in show running config")
        assert_true(router_id in sh_config_ospf_router_ids, f"ospf router id not changed in show running config")

        ospf_sum = self.spsession.execute("show ospf summary")
        bgp_sum = self.spsession.execute("show bgp summary")

        ospf_res = re.search(f"Router ID\s+:\s+({router_id})", ospf_sum)
        bgp_res = re.search(f"Local BGP Router ID:\s+({router_id});", bgp_sum)

        assert_true(bgp_res, "Unable to find Router ID in output, router id not changed successfully in case of BGP")
        assert_true(ospf_res, "Unable to find Router ID in output, router id not changed successfully in case of OSPF")

        self.step.genInfo(f"Router ID changed successfully in case of OSPF and BGP\n{ospf_res.group()}\n{bgp_res.group()}")

        self.step.genStep("Verify router id in show running config.")

    def tearDown(self):
        self.step.genStep("Clear BGP and OSPF configuration on Appliance")
        commands = ["configure terminal", "ospf disable", "bgp disable", "exit"]
        for cmd in commands:
            self.spsession.execute(cmd)
        self.step.genInfo("BGP and OSPF configuration cleared on Appliance")
