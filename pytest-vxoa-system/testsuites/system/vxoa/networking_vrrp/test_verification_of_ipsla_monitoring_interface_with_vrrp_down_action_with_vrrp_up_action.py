import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verification_of_ipsla_monitoring_interface_with_vrrp_down_action_with_vrrp_up_action
]
class test_verification_of_ipsla_monitoring_interface_with_vrrp_down_action_with_vrrp_up_action(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 18
    Verification of IP SLA monitoring Interface with VRRP down action
    author: wwei
    """


    def test_verification_of_ipsla_monitoring_interface_with_vrrp_down_action_with_vrrp_up_action(self):
        self.step.genStep("configure label for deployment on ecva,ecvb,ecvc.")
        self.configureDeploymentLabel()

        self.step.genStep("On ECVb, configure IPSLA with Monitor interface and VRRP down action")
        ipsla_data={"MGR_port-monitor_2":{"mgrName":"MGR_port-monitor_2","operation":{"OPR_port-monitor_3":{"type":"port-monitor","port-name":"wan0"}},"upAction":{"UP_ACTION_vrrp-prio_5":{"type":"vrrp-prio","port-name":"lan0","inc":"40"}},"downAction":{"DN_ACTION_vrrp-prio_4":{"type":"vrrp-prio","port-name":"lan0","dec":"20"}},"enable":True,"enabeStr":"Yes","comment":"","interval":30,"gms_marked":False}}
        appliancePostBySp('ipsla/config/managers', ipsla_data, self.sps[1])

        ipsla_data=applianceGetBySp('ipsla/config/managers',self.sps[1])

        self.step.genStep("configure overlay named test and apply it.")
        data={"name":"test","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        overlay_id = postGmsRestSession(tail_url="gms/overlays/config", post_data=data)

        data_regions={"1":{"0":{"name":"test","id":1,"topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=data_regions)

        self.step.genStep("apply overlay test on ecva,ecvb,ecvc")
        #apply_test_data={"1":["2.NE","0.NE","1.NE"]}
        #apply_test_data = {"1": self.nepks}
        apply_test_data = [{"nePk": self.nepks[0], "overlayId": overlay_id},
                           {"nePk": self.nepks[1], "overlayId": overlay_id},
                           {"nePk": self.nepks[2], "overlayId": overlay_id}]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_test_data)
        time.sleep(300)



        self.step.genStep("Configure vrrp on Authentication String: %s" % lab_credentials.get('vrrp_auth'))

        data_ecvb=[{"id":0,"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"1","auth":lab_credentials.get('vrrp_auth'),"desc":"","enable":"Up","priority":130,"vipaddr":self.vrrp_ip,"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""}]
        appliancePostBySp("vrrp",data_ecvb,sp=self.sps[1])

        self.step.genStep("Configure vrrp on ecvc,Authentication String: %s" % lab_credentials.get('vrrp_auth'))
        data_ecvc=[{"id":0,"pkt_trace":False,"adv_timer":1,"preempt":True,"holddown":10,"groupId":"1","auth":lab_credentials.get('vrrp_auth'),"desc":"","enable":"Up","priority":129,"vipaddr":self.vrrp_ip,"interface":"lan0","mode":"","master_transitions":"","masterip":"","uptime":"","vipowner":False,"vmac":""}]
        appliancePostBySp("vrrp",data_ecvc,sp=self.sps[2])

        self.step.genStep("The mode of VRRP configured at the beginning is backup on ecvb,ecvc")
        content_ecvb=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb=content_ecvb['mode']
        mode_ecvc=content_ecvc['mode']
        assert_equal(mode_ecvb,'backup')
        assert_equal(mode_ecvc,'backup')
        time.sleep(60)

        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvb) becomes the master")
        content_ecvb_2=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        assert_equal(content_ecvb_2['mode'],"master")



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
        content_ecvb_2=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc_2=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb_2=content_ecvb_2['mode']
        mode_ecvc_2=content_ecvc_2['mode']
        assert_equal(mode_ecvb_2,'backup')
        assert_equal(mode_ecvc_2,'master')
        assert_true(content_ecvb_2['priority']==130)
        assert_true(content_ecvb_2['priorityState']==110)

        assert_true(content_ecvc_2['priority']==129)
        assert_true(content_ecvc_2['priorityState']==129)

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
        content_ecvb_3=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc_3=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb_3=content_ecvb_3['mode']
        mode_ecvc_3=content_ecvc_3['mode']
        assert_equal(mode_ecvb_3,'master')
        assert_equal(mode_ecvc_3,'backup')
        assert_true(content_ecvb_3['priority'] == 130)
        assert_true(content_ecvb_3['priorityState'] == 150)

        self.step.genStep("Monitor the VRRP page from UP on ECVb and from CLI with show vrrp command")
        data_vrrp=self.spsessions[1].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 150" in data_vrrp)

        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_3=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvb_3)

        self.connectAppliance()
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)

            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp("vrrp",data=[], sp=self.sps[1])
            appliancePostBySp("vrrp",data=[], sp=self.sps[2])

            self.step.genStep("On ECVb, delete configure IPSLA.")
            ipsla_data ={}
            appliancePostBySp('ipsla/config/managers', ipsla_data, self.sps[1])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


