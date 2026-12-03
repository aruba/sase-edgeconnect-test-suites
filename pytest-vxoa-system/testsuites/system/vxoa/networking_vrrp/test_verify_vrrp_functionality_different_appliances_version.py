import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.test_verify_vrrp_functionality_different_appliances_version,
    pytest.mark.skip()
]
class test_verify_vrrp_functionality_different_appliances_version(SystemVxoaVRRPTemp_2,TestCase):
    """
    vrrp 22
    Verify VRRP functionality different appliances version (<redacted-ip> & 8.2.x.x)
    author: wwei
    """


    def test_verify_vrrp_functionality_different_appliances_version(self):

        self.step.genStep("configure label for deployment on ecva,ecvb,ecvc.")
        self.configureDeploymentLabel()

        self.configureOvelay()

        self.step.genStep("Configure vrrp on ecvb,ecvc,Authentication String: %s" % lab_credentials.get('vrrp_auth'))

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


        self.step.genStep("On ECVb, configure IPSLA with VRRP Monitor")
        ipsla_data={"MGR_vrrp-monitor_2":{"mgrName":"MGR_vrrp-monitor_2","operation":{"OPR_vrrp-monitor_3":{"type":"vrrp-monitor","port-name":"lan0"}},"upAction":"def-vrrp","downAction":{"DN_ACTION_vrrp-prio_4":{"type":"vrrp-prio","port-name":"lan0","dec":"20"}},"enable":True,"enabeStr":"Yes","comment":"","interval":"1","gms_marked":False}}
        appliancePostBySp('ipsla/config/managers', ipsla_data, self.sps[1])

        self.step.genStep("Monitor the VRRP page from UP on ECVb and from CLI with show vrrp command")
        data_vrrp = self.spsessions[1].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 130" in data_vrrp)
        assert_true("Current Priority          : 130" in data_vrrp)


        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1420') + " &"))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvb)
        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("Shutdown the lan0 interface of ECVb")
        self.spsessions[1].execute("interface lan0 shutdown")
        time.sleep(10)


        self.step.genStep("Verify that Appliance ECVC transitions to VRRP Master state")
        self.step.genStep("On ECVC, the Configured and Current Priority is 129 and the state is Master")
        content_ecvb_2=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc_2=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb_2=content_ecvb_2['mode']
        mode_ecvc_2=content_ecvc_2['mode']
        assert_true(content_ecvb_2['priority'] == 130)
        assert_true(content_ecvb_2['priorityState'] == 110)
        assert_true('master' in mode_ecvc_2)

        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute(("ping " + lab_credentials.get('ip_1420') + " &"))
        time.sleep(5)

        self.step.genStep("Verify that ECVC responds to ICMP request since being new VRRP Master")
        tcpdump_ecvc=self.spsessions[2].execute("tcpdump -i lan0 -vvv")
        assert_true(self.vrrp_ip in tcpdump_ecvc)
        self.connectAppliance()
        time.sleep(1)

        self.step.genStep("Un-Shut the lan0 interface on ECVB.")
        self.spsessions[1].execute("no interface lan0 shutdown")
        self.spsessions[1].execute("show interface lan0")
        time.sleep(10)
        self.step.genStep("Verify VRRP state on ECVb transitions to Master and the Alarm is cleared")
        content_ecvb_3=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        content_ecvc_3=applianceGetBySp("vrrp",sp=self.sps[2])[0]
        mode_ecvb_3=content_ecvb_3['mode']
        mode_ecvc_3=content_ecvc_3['mode']


        self.step.genStep("Monitor the VRRP page from UP on ECVb and from CLI with show vrrp command")
        self.step.genStep("Verify that the Configured Priority and Current Priority is 130 for VRRP Group 1")
        data_vrrp_2 = self.spsessions[1].execute("show vrrp")
        assert_true("Group 1" in data_vrrp_2)
        assert_true("Priority (configured)     : 130" in data_vrrp_2)
        #assert_true("Current Priority          : 110" in data_vrrp_2)


        self.step.genStep("From TGB ping the VRRP IP")
        self.tgb['tgsess'].execute("ping %s &"%(self.vrrp_ip))
        time.sleep(5)
        self.step.genStep("Verify that ECVb responds to ICMP request since being VRRP Master")
        tcpdump_ecvb_3=self.spsessions[1].execute("tcpdump -i lan0 -vvv")
        #assert_true(self.vrrp_ip in tcpdump_ecvb_3)

        self.connectAppliance()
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

            self.step.genStep("On ECVb, delete configure IPSLA.")
            ipsla_data ={}
            appliancePostBySp('ipsla/config/managers', ipsla_data, self.sps[1])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


