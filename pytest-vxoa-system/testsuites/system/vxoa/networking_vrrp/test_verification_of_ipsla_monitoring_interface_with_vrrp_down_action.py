import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verification_of_ipsla_monitoring_interface_with_vrrp_down_action
]
class test_verification_of_ipsla_monitoring_interface_with_vrrp_down_action(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 18
    Verification of IP SLA monitoring Interface with VRRP down action
    author: wwei
    """


    def test_verification_of_ipsla_monitoring_interface_with_vrrp_down_action(self):

        self.ipsla_data={"MGR_port-monitor_2":{"mgrName":"MGR_port-monitor_2","operation":{"OPR_port-monitor_3":{"type":"port-monitor","port-name":"wan0"}},"upAction":"def-vrrp","downAction":{"DN_ACTION_vrrp-prio_4":{"type":"vrrp-prio","port-name":"lan0","dec":"20"}},"enable":True,"enabeStr":"Yes","comment":"","interval":30,"gms_marked":False}}


        #apply_test_data={"1":["2.NE","0.NE","1.NE"]}
        #apply_test_data = {"1": self.nepks}
        self.systemVxoaVRRPTemp_2()



        self.step.genStep("Configure vrrp on ecvb,ecvc,Authentication String: %s" % lab_credentials.get('vrrp_auth'))

        self.config_vrrp('130',self.vrrp_ip,self.sps[1])

        self.config_vrrp('129', self.vrrp_ip,self.sps[2])

        time.sleep(60)

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvb) becomes the master")
        content_ecvb_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        assert_equal(content_ecvb_2['mode'],"master")
        content_ecvc =applianceGetBySp(RestURL.VRRP, sp=self.sps[2])[0]
        assert_equal(content_ecvc['mode'], 'backup')

        self.step.genStep("Verify that VRRP Master sends out Gratuitous ARP to the LAN hosts to inform ")
        tcpdump_ecvb=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        self.step.genStep("a.IP header TTL value should be 255")
        assert_true("ttl 255" in tcpdump_ecvb)

        self.step.genStep("b.Protocol field in IP header should be 112 (VRRP)")
        assert_true("VRRP (112)" in tcpdump_ecvb)

        self.step.genStep("c.IP Source should be LAN0 address of ECVb")
        assert_true((lab_credentials.get('ip_1421')) in tcpdump_ecvb)

        self.step.genStep("e.VRRP Protocol Version: 2")
        assert_true("VRRPv2" in tcpdump_ecvb)

        self.step.genStep("g.Virtual Router ID: 1")
        assert_true("vrid 1" in tcpdump_ecvb)

        self.step.genStep("h.Priority: 130")
        assert_true("prio 130" in tcpdump_ecvb)

        self.step.genStep("i.Auth Type: authtype simple")
        assert_true("authtype simple" in tcpdump_ecvb)

        self.step.genStep("j.Advertisement Interval: 1")
        assert_true("intvl 1s" in tcpdump_ecvb)

        self.step.genStep("k.IP address")
        assert_true(self.vrrp_ip in tcpdump_ecvb)

        self.step.genStep(lab_credentials.get('vrrp_auth'))
        assert_true(lab_credentials.get('vrrp_auth') in tcpdump_ecvb)

        self.connectAppliance()
        time.sleep(1)


        self.step.genStep("Monitor the VRRP page from UP on ECVb and from CLI with show vrrp command")
        data_vrrp=self.spsessions[1].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 130" in data_vrrp)

        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1420') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_2=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvb_2)

        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("Shutdown the WAN0 interface of ECVb")
        self.spsessions[1].execute("interface wan0 shutdown")
        time.sleep(30)

        self.step.genStep("Verify that after the Sampling interval of 30 seconds, the VRRP state on ECVb transitions to Backup since the IPSLA lowers the Priority by 20")
        self.step.genStep("Verify that on ECVA, the Configured Priority is 130 and Current priority is 110 and is in VRRP Backup State. On ECVC, the Configured and Current Priority is 129 and the state is Master")
        content_ecvb_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        content_ecvc_2=applianceGetBySp(RestURL.VRRP,sp=self.sps[2])[0]
        mode_ecvb_2=content_ecvb_2['mode']
        mode_ecvc_2=content_ecvc_2['mode']
        assert_equal(mode_ecvb_2,'backup')
        assert_equal(mode_ecvc_2,'master')
        assert_true(content_ecvb_2['priority']==130)
        assert_true(content_ecvb_2['priorityState']==110)

        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1420') + " &"))
        time.sleep(5)


        self.step.genStep("Verify that ECVC responds to ICMP request since being new VRRP Master")
        tcpdump_ecvc=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvc)

        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("Un-Shut the WAN0 interface on ECVB.")
        self.spsessions[1].execute("no interface wan0 shutdown")
        self.spsessions[1].execute("show interface wan0")
        time.sleep(30)

        self.step.genStep("Verify that after the Sampling interval of 30 seconds, the VRRP state on ECVb transitions to Master since the IPSLA resets the Priority back to 130")
        content_ecvb_3=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        content_ecvc_3=applianceGetBySp(RestURL.VRRP,sp=self.sps[2])[0]
        mode_ecvb_3=content_ecvb_3['mode']
        mode_ecvc_3=content_ecvc_3['mode']
        assert_equal(mode_ecvb_3,'master')
        assert_equal(mode_ecvc_3,'backup')

        self.step.genStep("Monitor the VRRP page from UP on ECVb and from CLI with show vrrp command")
        data_vrrp=self.spsessions[1].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 130" in data_vrrp)

        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_3=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvb_3)

        self.connectAppliance()
        time.sleep(1)

    def systemVxoaVRRPTemp_2(self):
        self.step.genStep("configure label for deployment on ecva,ecvb,ecvc.")
        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1', '2'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ['2'], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                       "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
        self.configIPSLA(self.ipsla_data,self.nepks[1])
        self.checkIPSLAStateUp()
        self.configIPSLA(self.ipsla_data,self.nepks[1])
        self.checkIPSLAStateUp()

    def tearDown(self):
        try:
            self.spsessions[1].execute("no interface wan0 shutdown")

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)

            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[2])

            self.step.genStep("On ECVb, delete configure IPSLA.")
            ipsla_data ={}
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsla_data, self.sps[1])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


