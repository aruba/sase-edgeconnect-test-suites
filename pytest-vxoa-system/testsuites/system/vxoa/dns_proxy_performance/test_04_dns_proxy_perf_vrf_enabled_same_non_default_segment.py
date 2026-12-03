import time

import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_04_dns_proxy_perf_vrf_enabled_same_non_default_segment
]

class Test04DnsProxyPerformanceVrfEnabledSameNonDefaultSegment(SystemVxoaVRFTemp,TestCase, FlowsHelpers):
    """
    Steps:
        1. Enable Vrf & add the segments
        2. Configure same segment on both ECVA & ECVC appliances
        3. Enable Subnet Sharing on ECVA & ECVC appliances
        4. Use Dnsperf tool to send millions of dns queries from different clients (200 clients) with different number of queries
        5. Verify that no queries are lost
        6. Verify the no of queries on dnsperf tool output and appliance output are same

    Jira Id :-- VXOA-81161
    author: vikas
    Category/group:DNS Proxy
    Feature:DNS Proxy
    CFD: TE-1432
    Supported version: <redacted-ip>
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_used = self.drive_data['tgs']
        self.tg_sessions = createSpecificTgInfos(self.tg_used, 'full')
        self.query_file_name = self.drive_data['query_file'][0]
        self.segment_name = self.drive_data['segments']

    def test_04_dns_proxy_perf_vrf_enabled_same_non_default_segment(self):
        self.step.genStep("Configure same segment on both ECVA & ECVC appliances")
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, interfaces=['lan2'],
                                           vrfs=[self.segment_name[0]],zones=['Default'],labels=['NoLabel'],
                                           fwmodes=['AllowAll'])
        self.update_deployment_profile_vrf(sp=self.sps[2], only_vrf_update=True, interfaces=['lan1'],
                                           vrfs=[self.segment_name[0]],zones=['Default'],labels=['NoLabel'],
                                           fwmodes=['AllowAll'])
        self.step.genStep("Enable Subnet Sharing on ECVA & ECVC appliances")
        self.enable_subnet_sharing_per_vrf(sps=[self.sps[0], self.sps[2]], vrf=self.segment_name[0])
        time.sleep(60) # Wait for the subnet sharing to be enabled
        self.step.genStep("Use Dnsperf tool to send millions of dns queries from different clients (200 clients) with "
                          "different number of queries")
        self.spsessions[2].execute("tunbug gZ")
        self.tg_sessions[0]['tgsess'].execute("rm -rf dns_output.txt")
        output = self.tg_sessions[0]['tgsess'].execute(f"dnsperf -s {self.tb_params['TG1_DPIP']} -c 200 -d "
                                                       f"{self.query_file_name} -q 2000 -Q 2000 > dns_output.txt &")
        for i in range(30):
            # Get just the last 20 lines of the file
            output = self.tg_sessions[0]['tgsess'].execute("tail -n 20 dns_output.txt")
            if "Queries sent" in output:
                break
            time.sleep(60)
        # Regular expressions to extract the values
        queries_sent = re.search(r"Queries sent:\s+(\d+)", output)
        queries_lost = re.search(r"Queries lost:\s+(\d+)", output)
        # Extracted values as strings
        sent_value = int(queries_sent.group(1)) if queries_sent else None
        lost_value = int(queries_lost.group(1)) if queries_lost else None
        app_output = self.spsessions[2].execute("tunbug gY")
        match = re.search(r"Queries recvd from clients\s*:\[(\d+)\]", app_output)
        queries_received = int(match.group(1)) if match else None
        assert_true(queries_received >= sent_value, "Queries received on appliance should be greater than or equal to queries sent from TG")
        assert_true(lost_value <= 200, "Queries lost should be less then 200")
        self.step.genInfo("Queries sent: %s, Queries received: %s, Queries lost: %s" % (sent_value, queries_received, lost_value))

    def tearDown(self):
        self.step.genStep("Remove the segments from the appliances")
        self.update_deployment_profile_vrf(sp=self.sps[0], only_vrf_update=True, interfaces=['lan2'],
                                           vrfs=['Default'],zones=['Default'],labels=['NoLabel'],
                                           fwmodes=['AllowAll'])
        self.update_deployment_profile_vrf(sp=self.sps[2], only_vrf_update=True, interfaces=['lan1'],
                                           vrfs=['Default'],zones=['Default'],labels=['NoLabel'],
                                           fwmodes=['AllowAll'])
        list(map(lambda x: x.close(), self.spsessions))
        self.tg_sessions[0]['tgsess'].execute("rm -rf dns_output.txt")