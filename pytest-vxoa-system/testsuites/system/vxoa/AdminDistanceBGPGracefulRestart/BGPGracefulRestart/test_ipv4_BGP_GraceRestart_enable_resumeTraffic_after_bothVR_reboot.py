import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


pytestmark = [
    pytest.mark.bgpGR_mini_regression,
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.trafficresume,
    pytest.mark.newGROUPbgp
]
class Test_ipv4_BGP_GracefulRestart_enable_resumeTraffic_after_bothVR_reboot(SystemVxoaBGPGracefulRestart,
                                                                             TestCase):
    """
    VXOA-: 
    author: cchao
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(
            " BGPGR enable with max_restart is 300, stale_path is 360, same config on cisco router, reboot master and backup, check traffic resumes after both VRs bootup.")
        self.step.genInfo(" Route does withdraw from SP1 when SP2 mark route down after bgp session destroy.")

        # self.crouter_vrrp_ip = '<redacted-ip>'
        # self.crouter_vrrp_ip_to_tg = '<redacted-ip>'

        # self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        # self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'

        # self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        # self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'

    def test_ipv4_BGP_GracefulRestart_enable_resumeTraffic_after_bothVR_reboot(self):

        self.systemVxoaBGPGracefulRestartTemp()
        d1 = d2 = d3 = d4 = d5 = 0
        rd1 = rd2 = rd3 = rd4 = rd5 = 0

        # Enable BGP Graceful Restart in ECVB
        # self.step.genStep(" Default value for max-restart-time to 120 and stale-path-time to 150. ")
        # self.ospfc=['bgp graceful-restart enable', 'bgp graceful-restart stale-path-time 150', 'bgp graceful-restart max-restart-time 120']
        # self.sp2.config_SP_OSPF(self.ospfc)
        # self.sp2.Check_BGP_GracefulRestart_status('Yes')

        self.step.genStep(" UI to change max-restart-time to 300 and stale-path-time to 360. ")
        subnet_data = {
            "graceful_restart_en": 'true',
            "asn": 100,
            "enable": 'true',
            "max_restart_time": 300,
            "stale_path_time": 360,
            "rtr_id": (lab_credentials.get('ip_1393'))
        }

        val2 = appliancePost(RestURL.BGP_CONFIG, subnet_data, other_app='yes')
        self.step.genInfo(val2)

        self.step.genStep(" Check max_restart_time is 300. ")
        val1 = self.flowthings.BGP_configPage_by_SP(RestURL.BGP_CONFIG, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(val1, indent=4))

        if val1["max_restart_time"] == 300:
            self.step.genInfo(" The new max_restart_time %s is set correctly by REST api" % val1["max_restart_time"])
        else:
            raise AssertionError(
                " The new max_restart_time %s is not set correctly by REST api" % val1["max_restart_time"])

        self.step.genStep(" Change VR10 max_restart_time to 300, stale_path_time to 360.")
        # r1 = self.vrs[0]['vr_sess'].execute("show version")
        # self.step.genInfo(r1)

        vrcli = ["config t", "router bgp 1000", "bgp graceful-restart restart-time 300",
                 "bgp graceful-restart stalepath-time 360", "exit", "exit"]
        for x in vrcli:
            r10 = self.vrs[0]['vr_sess'].execute(x, timeout=120)
            self.step.genInfo(r10)

        self.step.genStep(" Change VR11 max_restart_time to 300, stale_path_time to 360.")
        vrcliVR11 = ["config t", "router bgp 1000", "bgp graceful-restart restart-time 300",
                     "bgp graceful-restart stalepath-time 360", "exit", "exit"]
        for x in vrcliVR11:
            r11 = self.vrs[1]['vr_sess'].execute(x, timeout=120)
            self.step.genInfo(r11)

        self.step.genStep(" Config BGP in SP2. ")
        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                          'bgp neighbor %s remote-as 1000' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.crouter_vrrp_ip,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                          'bgp neighbor %s remote-as 1000 branch' % self.crouter_vrrp_ip, 'bgp enable',
                          'system auto-subnet bgp-redistribute enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        # Check SP2 have the bgp route.
        self.check_SP_has_route()
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()

        self.step.genStep(" Reset BGP to re-established because Graceful Restart value change . ")
        self.Reset_BGP()
        self.sp2.Check_BGP_GracefulRestart_status('Yes')

        # Check SP2 have the bgp route.         
        self.check_SP_has_route()
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()

        self.step.genStep(" IN tga1, PING %s " % self.tgb1_eth1)
        self.step.genStep(" Send traffic from end to end, tga1 to tgb1, no lost packet. ")
        self.tgs[0]['tgsess'].execute("nohup ping %s -c 9000000000 -s 1000 &" % self.tgb1_eth1)
        # self.tgs[0]['tgsess'].execute("nohup ping %s -c 9000000000 &" % self.tgb1_eth1)
        # The first 60 seconds.
        self.step.genInfo(" Waite traffic going for 60 seconds ...the first wait. ")
        time.sleep(60)

        max1, seq1 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1),
                                                         self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max1, seq1, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))

        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1),
                                                         self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(detailInfo2, indent=4))

        self.step.genInfo(" Following are from SP1..... ")
        self.step.genInfo("SP1 inbound lan pkts: %s" % detailInfo1['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP1 outbound wan pkts: %s" % detailInfo1['General']['Stats']['Outbound WAN pkts'])
        self.step.genInfo("SP1 outbound lan pkts: %s" % detailInfo1['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP1 inbound wan pkts: %s" % detailInfo1['General']['Stats']['Inbound WAN pkts'])
        self.step.genInfo(" Following are from SP2..... ")
        self.step.genInfo("SP2 inbound lan pkts: %s" % detailInfo2['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP2 outbound wan pkts: %s" % detailInfo2['General']['Stats']['Outbound WAN pkts'])
        self.step.genInfo("SP2 outbound lan pkts: %s" % detailInfo2['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP2 inbound wan pkts: %s" % detailInfo2['General']['Stats']['Inbound WAN pkts'])

        self.sp1WanOut1 = detailInfo1['General']['Stats']['Outbound WAN pkts']
        self.sp1WanIn1 = detailInfo1['General']['Stats']['Inbound WAN pkts']
        self.sp1LanOut1 = detailInfo1['General']['Stats']['Outbound LAN pkts']
        self.sp1LanIn1 = detailInfo1['General']['Stats']['Inbound LAN pkts']

        self.sp2WanOut1 = detailInfo2['General']['Stats']['Outbound WAN pkts']
        self.sp2WanIn1 = detailInfo2['General']['Stats']['Inbound WAN pkts']
        self.sp2LanOut1 = detailInfo2['General']['Stats']['Outbound LAN pkts']
        self.sp2LanIn1 = detailInfo2['General']['Stats']['Inbound LAN pkts']

        if self.sp1WanOut1 == self.sp2WanIn1:
            result1 = 1
            self.step.genInfo(" The first 60 seconds, same amount traffic out and in.")
        elif self.sp1WanOut1 > self.sp2WanIn1:
            d1 = int(self.sp1WanOut1) - int(self.sp2WanIn1)
            result1 = 2
            self.step.genInfo(" The first 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d1)
        elif self.sp1WanOut1 < self.sp2WanIn1:
            rd1 = int(self.sp2WanIn1) - int(self.sp1WanOut1)
            result1 = 3
            self.step.genInfo(" The first 60 seconds, SP2 wan in out more %s packets than SP1 wan out." % rd1)

            # reboot VR10 and VR11.
        self.step.genStep(" Reboot VR10 the vrrp master and reboot VR11. ")
        self.Reboot_VR_master()
        self.Reboot_VR_backup()
        self.step.genInfo(" Wait 30 seconds for VR10 and VR11 to real reboot. ")
        time.sleep(30)

        # self.step.genStep(" Start counting max_restart_time ....... ")
        # startT = time.time()

        self.step.genStep(" Wait 200 for both VRs to bootup. ")
        time.sleep(200)

        for loop in range(30):
            self.step.genInfo("Loop:%s" % loop)
            try:
                self.vr_names = ["VR10", "VR11"]
                self.vrs = createSpecificVRInfo(self.vr_names)
                break
            except Exception as e:
                self.step.genInfo("Exception:%s" % e)
            time.sleep(10)

        self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)

        self.step.genStep(" In VRB10 to check bgp is established , not idle because VRB10 is VRRP master . ")
        self.cflag1 = self.cflag2 = 0
        # v100 = self.vrs[0]['vr_sess'].execute("show version")
        v100 = self.vrs[0]['vr_sess'].execute("show ip bgp neighbor %s" % self.sp2_lan0, timeout=180)
        v100 = self.vrs[0]['vr_sess'].execute("show ip bgp neighbor %s" % self.sp2_lan0, timeout=180)
        self.step.genInfo("  Start here............................................... ")
        self.step.genInfo(v100)
        self.step.genInfo("  End here ............................................ ")
        m1 = re.search(r'BGP state = (Established),', v100)
        self.step.genInfo(m1)
        if m1 != None:
            if m1.group(1) == "Established":
                self.step.genInfo(" VR10 BGP is established with SP2.")
                self.cflag1 = 1
        else:
            self.step.genInfo(" not match bgp establish ")

            # v200 = self.vrs[0]['vr_sess'].execute("show version")
        v200 = self.vrs[0]['vr_sess'].execute("show vrrp brief")
        v200 = self.vrs[0]['vr_sess'].execute("show vrrp brief", timeout=180)
        self.step.genInfo(" ======---------------- show vrrp brief start here ----------------------============= ")
        self.step.genInfo(v200)
        self.step.genInfo(" ======---------------- show vrrp brief end here ----------------------============= ")
        v300 = v200.split("\n")
        for x in v300:
            self.step.genInfo(x)
            m2 = re.search(r'Gi2.*(Master)', x)
            if m2 != None:
                self.step.genInfo(" VR10 VRRP with SP2 is master.")
                self.cflag2 = 1
                break
            # else:
            #    self.step.genInfo(" VR10 VRRP should be master with SP2, but it is not.")

        self.step.genInfo("flag1: %s, flag2: %s" % (self.cflag1, self.cflag2))
        if self.cflag1 == 1 and self.cflag2 == 1:
            self.step.genInfo("VR10 is vrrp master and SP2 bgp is established with it. It is correct.")
            okstatus = 1
        else:
            index = 0
            while self.cflag1 != 1 and index < 6:
                self.step.genInfo("Loop %s..." % index)
                time.sleep(30)
                self.step.genStep(" In VRB10 to check bgp is established , not idle because VRB10 is VRRP master . ")
                self.cflag1 = self.cflag2 = 0
                # v100 = self.vrs[0]['vr_sess'].execute("show version")
                # v100 = self.vrs[0]['vr_sess'].execute("show ip bgp neighbor %s" % self.sp2_lan0, timeout=180)
                v100 = self.vrs[0]['vr_sess'].execute("show ip bgp neighbor %s" % self.sp2_lan0, timeout=180)
                self.step.genInfo("  Start here............................................... ")
                self.step.genInfo(v100)
                self.step.genInfo("  End here ............................................ ")
                m1 = re.search(r'BGP state = (Established),', v100)
                self.step.genInfo(m1)
                if m1 != None:
                    if m1.group(1) == "Established":
                        self.step.genInfo(" VR10 BGP is established with SP2.")
                        self.cflag1 = 1
                else:
                    self.step.genInfo(" not match bgp establish ")

                    # v200 = self.vrs[0]['vr_sess'].execute("show version")
                v200 = self.vrs[0]['vr_sess'].execute("show vrrp brief")
                v200 = self.vrs[0]['vr_sess'].execute("show vrrp brief", timeout=180)
                self.step.genInfo(
                    " ======---------------- show vrrp brief start here ----------------------============= ")
                self.step.genInfo(v200)
                self.step.genInfo(
                    " ======---------------- show vrrp brief end here ----------------------============= ")
                v300 = v200.split("\n")
                for x in v300:
                    self.step.genInfo(x)
                    m2 = re.search(r'Gi2.*(Master)', x)
                    if m2 != None:
                        self.step.genInfo(" VR10 VRRP with SP2 is master.")
                        self.cflag2 = 1
                        break
                    # else:
                    #    self.step.genInfo(" VR10 VRRP should be master with SP2, but it is not.")
                index += 1

            self.step.genInfo("flag1: %s, flag2: %s" % (self.cflag1, self.cflag2))
            if self.cflag1 == 1 and self.cflag2 == 1:
                self.step.genInfo("VR10 is vrrp master and SP2 bgp is established with it. It is correct.")
                okstatus = 1
            else:
                self.step.genInfo("VR10 should be master and should bgp establish with VR10")
                raise AssertionError(" VR10 should be master and should bgp establish with VR10")

        # Check SP2 have the bgp route.         
        self.check_SP_has_route()
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()

        # Check traffic
        self.step.genInfo(" Waite 10 seconds for traffic to go. ")
        time.sleep(30)

        max11, seq11 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1),
                                                           self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max11, seq11, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))

        max21, seq21 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1),
                                                           self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max21, seq21, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(detailInfo2, indent=4))

        self.step.genInfo(" Following are from SP1..... ")
        self.step.genInfo("SP1 inbound lan pkts: %s" % detailInfo1['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP1 outbound wan pkts: %s" % detailInfo1['General']['Stats']['Outbound WAN pkts'])
        self.step.genInfo("SP1 outbound lan pkts: %s" % detailInfo1['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP1 inbound wan pkts: %s" % detailInfo1['General']['Stats']['Inbound WAN pkts'])
        self.step.genInfo(" Following are from SP2..... ")
        self.step.genInfo("SP2 inbound lan pkts: %s" % detailInfo2['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP2 outbound wan pkts: %s" % detailInfo2['General']['Stats']['Outbound WAN pkts'])
        self.step.genInfo("SP2 outbound lan pkts: %s" % detailInfo2['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP2 inbound wan pkts: %s" % detailInfo2['General']['Stats']['Inbound WAN pkts'])

        self.sp1WanOut2 = detailInfo1['General']['Stats']['Outbound WAN pkts']
        self.sp1WanIn2 = detailInfo1['General']['Stats']['Inbound WAN pkts']
        self.sp1LanOut2 = detailInfo1['General']['Stats']['Outbound LAN pkts']
        self.sp1LanIn2 = detailInfo1['General']['Stats']['Inbound LAN pkts']

        self.sp2WanOut2 = detailInfo2['General']['Stats']['Outbound WAN pkts']
        self.sp2WanIn2 = detailInfo2['General']['Stats']['Inbound WAN pkts']
        self.sp2LanOut2 = detailInfo2['General']['Stats']['Outbound LAN pkts']
        self.sp2LanIn2 = detailInfo2['General']['Stats']['Inbound LAN pkts']

        self.step.genInfo("self.sp1WanOut2: %s" % self.sp1WanOut2)
        self.step.genInfo("self.sp2WanIn2: %s" % self.sp2WanIn2)
        if self.sp1WanOut2 == self.sp2WanIn2:
            result2 = 1
            self.step.genInfo(" The 2nd 60 seconds, same amount traffic out and in.")
        elif self.sp1WanOut2 > self.sp2WanIn2:
            d2 = int(self.sp1WanOut2) - int(self.sp2WanIn2)
            result2 = 2
            self.step.genInfo(" The 2nd 60 seconds, SP1 wan out more %s packets than SP2 wan in." % d2)
        elif self.sp2WanIn2 < self.sp1WanOut2:
            rd2 = int(self.sp2WanIn2) - int(self.sp1WanOut2)
            result2 = 3
            self.step.genInfo(" The 2nd 60 seconds, SP2 wan in out more %s packets than SP1 wan out." % rd2)

        self.step.genInfo(" Traffic before reboot both VRs. ")
        self.step.genInfo(" self.sp1WanOut1 : %s" % self.sp1WanOut1)
        self.step.genInfo(" self.sp2WanIn1  : %s" % self.sp2WanIn1)

        if int(self.sp2WanIn2) > 0:
            self.step.genInfo(" Traffic resume after both VRs reboot, sp2WanIn2 is bigger than zero. ")
        else:
            raise AssertionError(" Traffic does not resume after both VRs reboot, sp2WanIn2 is still zero.")

        self.tgs[1]['tgsess'].execute("killall -9 ping")
