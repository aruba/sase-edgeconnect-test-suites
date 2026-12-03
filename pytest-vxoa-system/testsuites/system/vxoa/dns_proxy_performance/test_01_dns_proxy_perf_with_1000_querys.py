import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_01_dns_proxy_perf_with_1000_querys
]
class Test01DnsProxyPerformancWith1000Querys(TestCase, FlowsHelpers):
    """
    Steps:
        1. Send 1000 dns queries using dnsperf tool
        2. Verify that no queries are lost
        3. Verify the no of queries on dnsperf tool output and appliance output are same

    Jira Id :-- VXOA-81158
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

    def test_01_dns_proxy_perf_with_1000_querys(self):

        self.step.genStep("Send 1000 dns queries using dnsperf tool")
        self.spsessions[2].execute("tunbug gZ")
        self.step.genInfo("Create a query file with 1000 queriies")
        self.tg_sessions[0]['tgsess'].execute(f"head -n 1000 {self.query_file_name} > first_1000_queries.txt")
        output = self.tg_sessions[0]['tgsess'].execute(f"dnsperf -s {self.tb_params['TG1_DPIP']} -d "
                                                    f"first_1000_queries.txt -n 10")

        # Regular expressions to extract the values
        queries_sent = re.search(r"Queries sent:\s+(\d+)", output)
        queries_lost = re.search(r"Queries lost:\s+(\d+)", output)

        # Extracted values as strings
        sent_value = int(queries_sent.group(1)) if queries_sent else None
        lost_value = int(queries_lost.group(1)) if queries_lost else None

        app_output = self.spsessions[2].execute("tunbug gY")
        match = re.search(r"Queries recvd from clients\s*:\[(\d+)\]", app_output)
        queries_received = int(match.group(1)) if match else None

        assert_true(queries_received >= sent_value,"Queries received on appliance should be greater than or equal to queries sent from TG")
        assert_true(lost_value <= 10, "Queries lost should be close to zero")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
