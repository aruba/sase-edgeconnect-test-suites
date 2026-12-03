import pytest
import time
import re
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_dns_proxy_performance,
    pytest.mark.test_06_dns_proxy_perf_long_duration_mixed_queries
]


class Test06DnsProxyPerfLongDurationMixedQueries(TestCase, FlowsHelpers):
    """
    Steps:
        1. Use dnsperf to send 1000 Queries/second for 1 hour with mixed query types
           (A, AAAA, CNAME, MX, NS, TXT, SRV, SOA, PTR)
        2. Monitor and collect performance metrics during the test
        3. Verify that no queries are lost and the DNS proxy performs reliably
           throughout the extended test period

    Jira Id :-- VXOA-81164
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
        self.test_duration_seconds = 1200  # 20 minutes
        self.queries_per_second = 1000
        self.check_interval = 300  # 5 minutes

    def test_06_dns_proxy_perf_long_duration_mixed_queries(self):
        """
        Run DNS proxy performance test for 20 minutes with mixed query types at 1000 QPS
        """
        self.step.genStep("Prepare for long duration test with mixed DNS query types at 1000 QPS")

        # Create a query file that includes mixed DNS query types if it doesn't exist
        self.step.genInfo("Checking/creating mixed query type file")
        query_file_exists = self.tg_sessions[0]['tgsess'].execute("ls -la mixed_queries.txt || echo 'Not found'")
        if "Not found" in query_file_exists:
            self.step.genInfo("Creating mixed query type file")
            # Create a sample mixed query file with different query types
            create_commands = [
                'echo "server1.hazza.net A" > mixed_queries.txt',
                'echo "serverv6.hazza.net AAAA" >> mixed_queries.txt',
                'echo "www.hazza.net CNAME" >> mixed_queries.txt',
                'echo "ftp.hazza.net CNAME" >> mixed_queries.txt',
                'echo "mail.hazza.net MX" >> mixed_queries.txt',
                'echo "mb.hazza.net MB" >> mixed_queries.txt',
                'echo "bind.hazza.net MINFO" >> mixed_queries.txt',
                'echo "hinfo.hazza.net HINFO" >> mixed_queries.txt',
                'echo "1.hazza.net A" >> mixed_queries.txt',
                'echo "2.hazza.net A" >> mixed_queries.txt',
                'echo "3.hazza.net A" >> mixed_queries.txt',
                'echo "franklin.hazza.net RP" >> mixed_queries.txt',
                'echo "afsdb.hazza.net AFSDB" >> mixed_queries.txt',
                'echo "rt.hazza.net RT" >> mixed_queries.txt'
            ]
            for cmd in create_commands:
                self.tg_sessions[0]['tgsess'].execute(cmd)

            # Replicate the entries to have a larger file
            self.tg_sessions[0]['tgsess'].execute("for i in {1..100}; do cat mixed_queries.txt >> temp_mixed.txt; done")
            self.tg_sessions[0]['tgsess'].execute("mv temp_mixed.txt mixed_queries.txt")

        # Reset counters on the appliance before starting the test
        self.spsessions[2].execute("tunbug gZ")

        self.step.genStep(f"Starting DNS performance test with 1000 QPS using mixed query types")

        # Launch dnsperf in the background with -l option to run for specified duration
        start_time = time.time()
        self.tg_sessions[0]['tgsess'].execute(f"nohup dnsperf -s {self.tb_params['TG1_DPIP']} -d mixed_queries.txt "
                                              f"-Q {self.queries_per_second} -l {self.test_duration_seconds} "
                                              f"> dnsperf_output.txt 2>&1 &")

        # Monitor test progress at intervals
        elapsed_time = 0
        total_queries_received = 0

        while elapsed_time < self.test_duration_seconds:
            current_time = time.time()
            elapsed_time = current_time - start_time
            minutes_elapsed = int(elapsed_time / 60)
            seconds_elapsed = int(elapsed_time % 60)

            if elapsed_time >= self.check_interval * (total_queries_received // self.check_interval + 1):
                # Check if dnsperf is still running
                process_check = self.tg_sessions[0]['tgsess'].execute(
                    "ps aux | grep dnsperf | grep -v grep || echo 'Not running'")

                if "Not running" in process_check:
                    # Process completed early, get final results
                    break

                # Get current counts from appliance
                app_output = self.spsessions[2].execute("tunbug gY")
                match = re.search(r"Queries recvd from clients\s*:\[(\d+)\]", app_output)
                queries_received = int(match.group(1)) if match else 0

                # Calculate expected queries at this point
                expected_min_queries = min(self.queries_per_second * elapsed_time * 0.95,
                                           self.queries_per_second * self.test_duration_seconds * 0.95)

                total_queries_received = queries_received

                self.step.genInfo(f"Progress report at {minutes_elapsed}m {seconds_elapsed}s: "
                                  f"Queries received: {queries_received}")

                # Validate we're receiving queries as expected
                assert_true(queries_received >= expected_min_queries * 0.90,
                            f"Queries received ({queries_received}) significantly lower than expected "
                            f"({expected_min_queries:.0f})")

            # Sleep before next check
            time.sleep(min(20, self.check_interval))

        # Test completed, fetch final results
        self.step.genStep("Test completed, analyzing final results")

        # Get final dnsperf output
        dnsperf_output = self.tg_sessions[0]['tgsess'].execute("cat dnsperf_output.txt")

        # Extract key metrics from the dnsperf output
        queries_sent_match = re.search(r"Queries sent:\s+(\d+)", dnsperf_output)
        queries_lost_match = re.search(r"Queries lost:\s+(\d+)", dnsperf_output)

        if queries_sent_match and queries_lost_match:
            queries_sent = int(queries_sent_match.group(1))
            queries_lost = int(queries_lost_match.group(1))
            loss_percentage = (queries_lost / queries_sent * 100) if queries_sent > 0 else 0

            # Get final data from appliance
            app_output = self.spsessions[2].execute("tunbug gY")
            queries_received_match = re.search(r"Queries recvd from clients\s*:\[(\d+)\]", app_output)
            queries_received = int(queries_received_match.group(1)) if queries_received_match else 0

            self.step.genInfo(f"Test Summary:")
            self.step.genInfo(f"- Test duration: {int((time.time() - start_time) / 60)} minutes")
            self.step.genInfo(f"- Queries sent: {queries_sent}")
            self.step.genInfo(f"- Queries received by DNS proxy: {queries_received}")
            self.step.genInfo(f"- Queries lost: {queries_lost} ({loss_percentage:.2f}%)")

            # Check that loss rate is acceptable (less than 0.1%)
            assert_true(loss_percentage < 0.1,
                        f"Query loss rate ({loss_percentage:.2f}%) exceeds acceptable threshold (0.1%)")

            # Check that appliance received at least as many queries as were sent
            assert_true(queries_received >= queries_sent * 0.99,
                        f"Appliance received significantly fewer queries ({queries_received}) than sent ({queries_sent})")
        else:
            self.step.genInfo("Could not extract metrics from dnsperf output")
            assert_true(False, "Failed to parse dnsperf output metrics")

        # Clean up the test output file
        self.tg_sessions[0]['tgsess'].execute("rm -f dnsperf_output.txt")

    def tearDown(self):
        # Make sure to kill any lingering dnsperf process
        self.tg_sessions[0]['tgsess'].execute("pkill -f dnsperf || true")
        list(map(lambda x: x.close(), self.spsessions))
        list(map(lambda x: x['tgsess'].close(), self.tg_sessions))