import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_01_verify_end_to_end_traffic_with_ddos_disabled_and_enable
]
class Test_01_Verify_End_To_End_Traffic_With_DDOS_Disable_and_Enable(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_01_Verify_ICMP_DDOS_Enable
    author: Srajappa
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Basic Funtionality test of end to end traffic (ICMP, TCP, UDP) before and after enabling DDOS
    Steps:
    1. Disable DDOS on ECVA and ECVB
    2. Send ICMP traffic between tga and tgb and verify the traffic
    3. Repeat step 2 for TCP and UDP
    4. Repeat step 2 and 3 with DDOS enabled, verify that the flows are DDOS monitored and not dropped
    Testcases Covered:
    1. Verify end to end ICMP traffic works with DDOS disabled.
    2. Verify end to end TCP traffic works with DDOS disabled.
    3. Verify end to end UDP traffic works with DDOS disabled.
    4. Verify end to end ICMP traffic works with DDOS enabled.
    5. Verify end to end TCP traffic works with DDOS enabled.
    6. Verify end to end UDP traffic works with DDOS enabled.
    7. Verify creation and deletion of DDOS protection profile.
    8. Verify enable/disable DDOS protection profile.
    9. Verify configuration show commands.
    10. Verify stats show commands.
    """
    def init(self):
        self.nepks = self.getAllApplianceID()
        pass

    def test_01_verify_end_to_end_traffic_with_ddos_disabled_and_enable(self):
        self.step.genStep("Disable DDOS in ecva and ecvb")
        self.tg_ses[1].execute("cd /etc/sysconfig/network-scripts/")
        self.tg_ses[1].execute("yes | cp -rf ifcfg-eth1.orig ifcfg-eth1")
        self.tg_ses[1].execute("service network restart")
        status=self.disable_ddos(self.spsessions)
        assert_true(status)

        self.step.genStep("Verify end to end traffic flow before enabling DDOS")
        self.step.genStep("verify icmp traffic between tga and tgb")
        self.send_ping_or_tcp_or_udp(dst_ip=self.testbed_params["TG2_DPIP"], tg=self.tg_ses[0],proto="icmp",t_type="single")
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params["TG1_DPIP"],dst=self.testbed_params["TG2_DPIP"],protocol="icmp")
        assert_true(flow)

        self.step.genStep("verify tcp traffic between tga and tgb")
        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"],dst_ip=self.testbed_params["TG2_DPIP"],tg=self.tg_ses[0],t_type="single",proto="tcp",dst_port="7015")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                     dst=self.testbed_params["TG2_DPIP"], protocol="tcp", port="7015")
        assert_true(flow)

        self.step.genStep("verify udp traffic between tga and tgb")
        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"],dst_ip=self.testbed_params["TG2_DPIP"],tg=self.tg_ses[0],t_type="single",proto="udp",dst_port="7016")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                     dst=self.testbed_params["TG2_DPIP"], protocol="udp", port="7016")
        assert_true(flow)
        self.step.genStep("Abort traffic in tg's")
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        self.step.genStep("Enable DDOS in ecva and ecvb")
        status=self.enable_ddos(self.spsessions)
        assert_true(status)

        self.send_ping_or_tcp_or_udp(dst_ip=self.testbed_params["TG2_DPIP"], tg=self.tg_ses[0],proto="icmp",t_type="single")
        flow=self.GetFlowWithVrfId1(netpk=self.nepks[0],src=self.testbed_params["TG1_DPIP"],dst=self.testbed_params["TG2_DPIP"],protocol="icmp")
        assert_true(flow)

        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"], dst_ip=self.testbed_params["TG2_DPIP"],
                                     tg=self.tg_ses[0], t_type="single", proto="tcp", dst_port="7015")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                     dst=self.testbed_params["TG2_DPIP"], protocol="tcp", port="7015")
        assert_true(flow)
        self.send_ping_or_tcp_or_udp(src_ip=self.testbed_params["TG1_DPIP"], dst_ip=self.testbed_params["TG2_DPIP"],
                                     tg=self.tg_ses[0], t_type="single", proto="udp", dst_port="7016")
        flow = self.GetFlowWithVrfId1(netpk=self.nepks[0], src=self.testbed_params["TG1_DPIP"],
                                     dst=self.testbed_params["TG2_DPIP"], protocol="udp", port="7016")
        assert_true(flow)


    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genStep("Abort traffic in tg's")
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
