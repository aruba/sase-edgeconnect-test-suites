from unittest import TestCase
import pytest
import lab_credentials
import os, sys, re
from api.common.temp_dependency import *
from api.common.apmgm_dependency import *
from api.common.vrcli import *
from numpy.ma.testutils import assert_not_equal

pytestmark = [pytest.mark.ipv6_segmentation_dualstack, pytest.mark.test_33_http_and_https_ipsla_over_dualstack_inet_breakout]


class test33httpandhttpsipslaoverdualstackinetbreakout(SystemVxoaIpv6SegmentationEdgeHaDualStack, TestCase):
    """
    Test Case: IPSLA HTTP and https and PING on ipv4 Interface INET breakout
    Author: shankar
    Supported Version: <redacted-ip>+
    Category: routing
    Feature: ipv6 segmentation
	Testbed: SQA-AUTO23
    BUD_ID: VXOA-86379

    This test verifies the following on a dual stack (IPv4/IPv6) interface:

    Steps:
        1. Update label on IPv4 WAN interfaces.
        2. Update IPSLA ping IP addresses in BIO INET breakout.
        3. Check IPSLA ping status using 'show ip-tracking ipsla-ip-debug'.
        4. Assert that the actual IPSLA state matches the expected state for all monitored IPs.
    Each step is logged using self.step.genInfo for traceability and reporting.
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.components = ApMgmGlobals.getTestbed().testbed["components"]
        self.tb_para = ApMgmGlobals.getTestbed().testbed["parameters"]
        self.tg_names = ["SQA-AUTO23-TGA1"]
        self.sp_names = ["SQA-AUTO23-ECVA","SQA-AUTO23-ECVC"]
        self.default_vrf = "Default"
        self.segments = self.drive_data['all_segments']
        self.zone = self.drive_data['all_zones']
        self.wan_interface = ["wan0", "wan1", "wan2"]
        self.lan_interface = ["lan0", "lan2"]
        self.src_ip = self.tb_para["TGA1-ETH1"]
        self.dest_ip = self.tb_para["TGB1-ETH1"]
        self.overlay_name = "ipv6_segment"
        self.traffic_type = "ping"
        self.ip_type = 'ipv4'

    def setUp(self):
        logger.info("setup started")
        self.init()
        self.vrf_init()
        self.tgs = createSpecificTgInfos(self.tg_names, "full")
        self.sps = []
        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.add_gms_interface_label()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.all_segments = self.drive_data['all_segments']
        self.all_zones = self.drive_data['all_zones']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.dep_zones = self.drive_data['dep_zones']
        self.dep_vrfs = self.all_segments
        self.dep_zones = self.all_zones
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.wan0_label = self.wan_labels[self.drive_data["all_wan_labels"][0]]
        self.wan1_label = self.wan_labels[self.drive_data["all_wan_labels"][1]]
        self.wan0_sub_label = self.wan_labels[self.drive_data["all_wan_labels"][2]]
        self.wan1_sub_label = self.wan_labels[self.drive_data["all_wan_labels"][3]]
        self.wan0_ipv4_label = self.wan_labels[self.drive_data["all_wan_labels"][4]]
        self.wan1_ipv4_label = self.wan_labels[self.drive_data["all_wan_labels"][5]]
        self.acl_name = "overlayAcl"
        self.nepks = []
        for ne in self.sp_names:
            netpk = self.gmsrest.getAppliancesNepk(ne)
            self.nepks.append(netpk)
        self.apply_nepks = [self.nepks[0],self.nepks[1]]
        self.http_urls = ("http://" + lab_credentials.get('ip_3020') + ",https://" + lab_credentials.get('ip_0385'))
        self.http_urls_ipv6 = ("http://" + lab_credentials.get('ip6_0222') + ",https://dnslabs.nl")
        self.http_urls_usr = ("http://" + lab_credentials.get('ip_3020') + ",https://" + lab_credentials.get('ip_0385') + ",http://%s,https://%s") % (lab_credentials.get('ipsla_host'), lab_credentials.get('ipsla_host'))
        self.http_dns = "https://%s" % lab_credentials.get('ipsla_host')
        self.ipsla_ping = ((lab_credentials.get('ip6_0222') + "," + lab_credentials.get('ip6_0223') + ",") + lab_credentials.get('ip_3020') + "," + lab_credentials.get('ip_0385'))


    def test_33a_http_https_ipsla_over_ipv4_inet_breakout(self):
        self.step.genInfo("Test1: Update label on both ipv6 and upv4 interface and verify ipsla ping")
        self.update_deployment(self.sps[0], interface=self.wan_interface[0], label="", sub_label=self.wan0_sub_label)
        self.update_deployment(self.sps[0], interface=self.wan_interface[1], label="",
                               sub_label=self.wan1_sub_label)
        self.step.genInfo("Test1: Update label on ipv4 interface and verify http and https")
        self.update_gms_http_ipsla(self.http_urls)
        time.sleep(100)
        ipsla_http_data = self.spsessions[0].execute("show ip-tracking ipsla-http-debug")
        actual = self.get_ipsla_ip_state(ipsla_http_data)
        expected = [{'url': ('http://' + lab_credentials.get('ip_3020')), 'state': 'UP', 'interface': 'wan1:1'},
                    {'url': ('https://' + lab_credentials.get('ip_0385')), 'state': 'UP', 'interface': 'wan1:1'}]
        for i in expected:
            self.step.genInfo(f"Assertion :\nActual: {actual}\nExpected: {i}")
            assert_true(i in actual)

    def test_33e_ipsla_ping_over_ipv4_inet_breakout(self):
        self.step.genInfo("Update ipsla ping ip addresses in bio inet breakout")
        self.update_ipsla_with_ipv6_dns(ips=self.ipsla_ping)
        time.sleep(100)
        self.step.genInfo("Check ipsla ping status")
        ipsla_data = self.spsessions[0].execute("show ip-tracking ipsla-ip-debug")
        actual = self.get_ipsla_ip_state(ipsla_data)
        expected = [{'ip': (lab_credentials.get('ip6_0222')), 'state': 'DOWN', 'interface': 'wan1:1'},
                    {'ip': (lab_credentials.get('ip6_0223')), 'state': 'DOWN', 'interface': 'wan1:1'},
                    {'ip': (lab_credentials.get('ip_3020')), 'state': 'UP', 'interface': 'wan1:1'},
                    {'ip': (lab_credentials.get('ip_0385')), 'state': 'UP', 'interface': 'wan1:1'},
                    {'ip': (lab_credentials.get('ip_0385')), 'state': 'DOWN', 'interface': 'wan1'},
                    {'ip': (lab_credentials.get('ip_3020')), 'state': 'DOWN', 'interface': 'wan1'}]
        logger.info("logging actual ")
        logger.info(actual)
        for i in expected:
            self.step.genInfo(f"Assertion :\nActual: {actual}\nExpected: {i}")
            assert_true(i in actual)

    def test_33c_ipsla_ipv4_and_dns_over_ipv4_inet_breakout(self):
        self.step.genInfo("Test2: Update label on ipv4 interface and verify ipsla http")
        self.update_gms_http_ipsla(self.http_urls_usr)
        time.sleep(100)
        ipsla_http_data = self.spsessions[0].execute("show ip-tracking ipsla-http-debug")
        actual = self.get_ipsla_ip_state(ipsla_http_data)
        expected = [{'url': ('http://' + lab_credentials.get('ip_3020')), 'state': 'UP', 'interface': 'wan1:1'},
                    {'url': ('https://' + lab_credentials.get('ip_0385')), 'state': 'UP', 'interface': 'wan1:1'},
                    {'url': 'http://' + lab_credentials.get('ipsla_host'), 'state': 'UP', 'interface': 'wan1:1'},
                    {'url': 'https://' + lab_credentials.get('ipsla_host'), 'state': 'UP', 'interface': 'wan1:1'}]
        for i in expected:
            msg=f"Assertion :\nActual: {actual}\nExpected: {i}"
            self.step.genInfo(msg)
            assert_true(i in actual,msg=msg)

    def test_33d_ipsla_ipv6_over_ipv4_inet_breakout(self):
        self.step.genInfo("Test4: Update label on ipv4 interface and verify ipsla http")
        self.update_gms_http_ipsla(self.http_urls_ipv6)
        time.sleep(100)
        ipsla_http_data = self.spsessions[0].execute("show ip-tracking ipsla-http-debug")
        actual = self.get_ipsla_ip_state(ipsla_http_data)
        expected = [{'url': ('http://' + lab_credentials.get('ip6_0222')), 'state': 'DOWN', 'interface': 'wan1:1'},
                    {'url': 'https://dnslabs.nl', 'state': 'INIT', 'interface': 'wan1:1'}]
        for i in expected:
            self.step.genInfo(f"Assertion :\nActual: {actual}\nExpected: {i}")
            assert_true(i in actual)

    def test_33b_ipsla_dns_over_ipv4_inet_breakout(self):
        self.step.genInfo("Test5: Update label on both ipv6 and upv4 interface and verify ipsla http with bracket")
        self.update_gms_http_ipsla(self.http_dns)
        time.sleep(100)
        ipsla_http_data = self.spsessions[0].execute("show ip-tracking ipsla-http-debug")
        actual = self.get_ipsla_ip_state(ipsla_http_data)
        expected = [{'url': 'https://' + lab_credentials.get('ipsla_host'), 'state': 'UP', 'interface': 'wan1:1'}]
        for i in expected:
            self.step.genInfo(f"Assertion :\nActual: {actual}\nExpected: {i}")
            assert_true(i in actual)

    def tearDown(self):
        clearAllTgInfos(self.tgs)
        for ses in self.spsessions:
            ses.execute('active-flows reset-all')
            ses.close()

