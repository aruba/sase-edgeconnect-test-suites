import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verify_vrrp_priority_when_ipsla_is_configured_and_vrrp_interface_is_toggled,
    pytest.mark.skip()
]
class test_verify_vrrp_priority_when_ipsla_is_configured_and_vrrp_interface_is_toggled(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 36,
    Verify VRRP Priority when IPSLA is configured and VRRP interface is toggled.
    author: wwei
    """


    def test_verify_vrrp_priority_when_ipsla_is_configured_and_vrrp_interface_is_toggled(self):

        self.step.genStep("configure label for deployment on ecva,ecvb,ecvc.")
        self.configureDeploymentLabel()

        self.configureOvelay()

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

        self.step.genStep("On ECVB, configure IPSLA with Monitor PING IP address and VRRP down action")
        config_data={"MGR_ip-monitor_2":{"mgrName":"MGR_ip-monitor_2","operation":{"OPR_ip-monitor_3":{"type":"ip-monitor","ip-monitor-ip":(lab_credentials.get('ip_1413')),"ka":1,"sample-int":3,"up-thresh":3,"dn-thresh":"10","loss-up-thresh":"0","loss-dn-thresh":"0","rtt-up-thresh":"0","rtt-dn-thresh":"0","port-name":"wan0","metric-combination":"metric-or"}},"upAction":"def-vrrp","downAction":{"DN_ACTION_vrrp-prio_4":{"type":"vrrp-prio","port-name":"lan0","dec":"20"}},"enable":True,"enabeStr":"Yes","comment":"","interval":"10","gms_marked":False}}
        appliancePostBySp("ipsla/config/managers",config_data,sp=self.sps[1])


        self.step.genStep("Monitor the VRRP page from UP on ECVb and from CLI with show vrrp command")
        data_vrrp = self.spsessions[1].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 130" in data_vrrp)


        self.step.genStep("From TGb ping the VRRP IP")
        self.tgb['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvb)
        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("Toggle the LAN0 interface of ECVb with Shut/ No Shut")
        self.spsessions[1].execute("no interface lan0 shutdown")
        self.spsessions[1].execute("show interface lan0")
        time.sleep(10)
        self.step.genStep("Verify the VRRP states of ECVb and ECVC")
        content_ecvb_3=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc_3=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb_3=content_ecvb_3['mode']
        mode_ecvc_3=content_ecvc_3['mode']


        self.step.genStep("Verify the Priority of VRRP ID 1 after LAN0 interface is UP on ECVb")
        self.spsessions[1].execute("no interface lan0 shutdown")
        self.spsessions[1].execute("show interface lan0")
        time.sleep(10)
        self.step.genStep("Verify the VRRP states of ECVb and ECVC")
        content_ecvb_4=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc_4=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb_4=content_ecvb_4['mode']
        mode_ecvc_4=content_ecvc_4['mode']
        time.sleep(1)


    def tearDown(self):
        try:
            self.spsessions[1].execute("no interface lan0 shutdown")

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(60)

            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp("vrrp",data=[], sp=self.sps[1])
            appliancePostBySp("vrrp",data=[], sp=self.sps[2])

            self.step.genStep("On ECVB, configure IPSLA with Monitor PING IP address and VRRP down action")
            config_data ={}
            appliancePostBySp("ipsla/config/managers", config_data, sp=self.sps[1])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)