import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsdatabase import setGeoLocation
from api.common.cli_dependency import *
import re


pytestmark = [
    pytest.mark.test_CFD_TE_811_vrrp_failure_after_redd_process_restart
]
class TestCFDTE811VrrpFailureAfterReddProcessRestart(SystemVxoaTemp, TestCase):
    """
    VXOA-61435: CFD TE-811 Test case to reproduce the issue VXOA_58181 ,VRRP Failure after redd process restart command execution
    author: shankar
    Supported version:<redacted-ip>_89935,<redacted-ip>
    Category/group:Switching
    Feature:VRRP
    
    Steps:
    Problem: 

1) Post redd process is restarted, VRRP is NOT working (not getting initiated properly)
2) During bootup of the appliance, CLI access is taking longer time 

Reproduced with <redacted-ip>_89685 and verified with <redacted-ip>_89935.

Steps:

1. ecvA/ecvB are edge HA pair.
2. ecvA is configured with VRRP higher priority of 200 and preemption is enabled.
3. ecvA (<redacted-ip>) is VRRP master and ecvB (<redacted-ip>) is VRRP backup.
4. Upon bootup, VRRP is working as expected and VRRP master ecvA is sending out VRRP messages.
5. Restart the redd process on vrrp master ecvA
6. Without fix: The problem is that Post redd process comes up and ready, ecvA is NOT initializing as either master or backup and not sending any VRRP.
7. With fix: Post redd process comes up and ready, ecvA should assume as VRRP master and send out the VRRP messages on lan segment.
8. Restart the redd process on both ecvA and ecvB and make sure that ecvA will become master post redd process comes up and ready.
9. Reboot both ecvA and ecvB, and make sure that CLI session is accessible within 2-3 minutes post appliances are up. Also, make sure VRRP is working fine upon bootup.
    
    """

    def setUp(self):
        self.base_init()
        self.drive_data_VXOA_56117 = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata_VXOA_56117.csv")
        self.HA_appliances = self.drive_data_VXOA_56117['vrf2_HA1_appliances']
        self.flow_ips = self.drive_data_VXOA_56117['vrf2_flow_ips']
        self.traffic_endpoints = self.drive_data_VXOA_56117['vrf2_traffic_endpoints']
        self.tg1= createSpecificTgInfos([self.traffic_endpoints[0]], 'full')[0]["tgsess"]
        self.tg2 = createSpecificTgInfos([self.traffic_endpoints[1]], 'full')[0]["tgsess"]
        self.vrrp_ip = self.drive_data_VXOA_56117['vrf2_vrrp_ip'][0]
        self.sps_name=['autovrf2-ecva','autovrf2-ecvb', 'autovrf2-ecvc','autovrf2-ecvd']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.nepk2 = self.gmsrest.getAppliancesNepk(self.sps[1]['name'])
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1))
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2))
        self.old_app1_deployment = copy.deepcopy(app1_deployment)
        self.old_app2_deployment = copy.deepcopy(app2_deployment)
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.create_label(type="wan", name="MPLS1")
        self.create_label(type="wan", name="MPLS2")
        self.create_label(type="wan", name="INET1")
        self._add_Lan_WAN_label(interface="wan0",sp=self.sps[2],lable="MPLS1",type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[2], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")



    def test_VXOA_58181_repro(self):
        self.config_HA()
        self.step.genStep("Configure vrrp on ecva,Authentication String: %s" % lab_credentials.get('vrrp_auth'))
        self.config_vrrp(200,self.vrrp_ip,self.sps[0])
        self.step.genStep("Configure vrrp on ecvb,Authentication String: %s" % lab_credentials.get('vrrp_auth'))
        self.config_vrrp(129, self.vrrp_ip, self.sps[1])
        time.sleep(15)
        self.step.genStep("Monitor the VRRP page from UP on ECVa and from CLI with show vrrp command")
        data_vrrp = self.spsessions[0].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 200" in data_vrrp)
        assert_true("Current Priority          : 200" in data_vrrp)
        self.step.genStep("vrrp on ecva should become vrrp master.")
        content_ecva=applianceGetBySp("vrrp",sp=self.sps[0])[0]
        mode_ecva=content_ecva['mode']
        assert_equal(mode_ecva,'master')
        self.step.genStep("check vrrp messages exchanged on ecva ")
        applianceCliToShell(self.spsessions[0])
        tcpdump_ecva = self.spsessions[0].execute(("timeout 5 tcpdump -v -i lan0 host " + lab_credentials.get('ip_3142')))
        time.sleep(15)
        assert_true("vrrp" in tcpdump_ecva)
        applianceShellToCli(self.spsessions[0])
        self.step.genStep("Create BIO and apply ")
        self.createBIO()
        self.applyBIO(BIO="Catchall", sps=[self.sps[0],self.sps[2]])
        self.step.genStep("send and verify ping between tga2 and tgc2")
        self.sendallTraffic(src=self.traffic_endpoints[0], dst=self.traffic_endpoints[1], ping=True)
        self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1], sp=self.sps[0], port='0', section='General', sub_section='Route', flow_field='Tx Action', value='Passthrough_MPLS1_wan0')
        self.step.genStep("restart redd process on ecva")
        self.spsessions[0].execute("pm process redd restart")
        time.sleep(20)
        self.step.genStep("check vrrp messages exchanged on ecva ")
        applianceCliToShell(self.spsessions[0])
        tcpdump_ecva = self.spsessions[0].execute(("timeout 5 tcpdump -v -i lan0 host " + lab_credentials.get('ip_3142')))
        time.sleep(20)
        assert_true("vrrp" in tcpdump_ecva)
        self.step.genStep("restart redd process on ecva and ecvb")
        applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute("pm process redd restart")
        self.spsessions[1].execute("pm process redd restart")
        time.sleep(20)
        self.step.genStep("Monitor the VRRP page from UP on ECVa and from CLI with show vrrp command")
        data_vrrp = self.spsessions[0].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 200" in data_vrrp)
        assert_true("Current Priority          : 200" in data_vrrp)
        self.step.genStep("vrrp on ecva should become vrrp master.")
        content_ecva=applianceGetBySp("vrrp",sp=self.sps[0])[0]
        mode_ecva=content_ecva['mode']
        assert_equal(mode_ecva,'master')
        self.step.genStep("reboot both ecva and ecvb")
        for spsession in self.spsessions:
            spsession.execute("write memory")
            spsession.execute("reboot")
        self.step.genInfo("Waiting 120s rebooting...")
        time.sleep(30)
        for i in range(10):
            try:
                self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
                self.spsessions = [ApplianceSession(x) for x in self.sps]
                break
            except Exception as e:
                self.step.genInfo("Exception:%s" % e)
                self.step.genInfo("Sleep 10s, try again.")
                time.sleep(10)
        if i == 10:
            raise Exception(e)
        self.step.genStep("verify vrrp status after reboot on ecva and ecvb")
        data_vrrp = self.spsessions[0].execute("show vrrp")
        assert_true("Group 1" in data_vrrp)
        assert_true("Priority (configured)     : 200" in data_vrrp)
        assert_true("Current Priority          : 200" in data_vrrp)
        self.step.genStep("vrrp on ecva should become vrrp master.")
        content_ecva=applianceGetBySp("vrrp",sp=self.sps[0])[0]
        mode_ecva=content_ecva['mode']
        assert_equal(mode_ecva,'master')





    def config_HA(self):
        "Configure HA between ecva and ecvb lan1 interface"
        data={
              "0": {
                "appliances": [
                  {
                    "nePk": self.nepk1,
                    "haIf": "lan1",
                    "haSyncInfo": {
                      "haSyncInterface": "lan1.164",
                      "localIP": (lab_credentials.get('ip_2867')),
                      "peerIP": (lab_credentials.get('ip_2866')),
                      "vlanMask": 0
                    }
                  },
                  {
                    "nePk": self.nepk2,
                    "haIf": "lan1",
                    "haSyncInfo": {
                      "haSyncInterface": "lan1.164",
                      "localIP": (lab_credentials.get('ip_2866')),
                      "peerIP": (lab_credentials.get('ip_2867')),
                      "vlanMask": 0
                    }
                  }
                ],
                "subnet": (lab_credentials.get('ip_2853') + "/24"),
                "mask": 30,
                "vlanStart": 100
              }
            }
        postGmsRestSession(GmsRestURL.HAGROUPS, data)

    def config_vrrp(self,prio,vrrp_ip,sps):
        "Configure vrrp on appliance"

        data_ecv = [{"id": 0, "pkt_trace": False, "adv_timer": 1, "preempt": True, "holddown": 10, "groupId": "1",
                      "auth": lab_credentials.get('vrrp_auth'), "desc": "", "enable": "Up", "priority": prio, "vipaddr": vrrp_ip,
                      "interface": "lan0", "mode": "", "master_transitions": "", "masterip": "", "uptime": "",
                      "vipowner": False, "vmac": ""}]
        appliancePostBySp("vrrp", data_ecv, sp=sps)



    def _add_Lan_WAN_label(self, interface=None,sp=None,lable=None,type=None ):
        label_id=self.get_label_id(label_names=[lable], int_type=type)
        self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        status=False
        for j,i in enumerate(self.output["modeIfs"]):
            if i["ifName"] == interface:
                self.output["modeIfs"][j]["applianceIPs"][0]["label"]=label_id[0]
                status=True
            else:
                continue
        appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
        return status



    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.tg1.execute("pkill ping")
            self.tg2.execute("pkill ping")
            self.step.genStep("delete vrrp on ecvb,ecvc")
            appliancePostBySp("vrrp", data=[], sp=self.sps[0])
            appliancePostBySp("vrrp", data=[], sp=self.sps[1])
            postGmsRestSession(GmsRestURL.HAGROUPS, {})
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.old_app1_deployment, sp=self.sps[0])
            appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.old_app2_deployment, sp=self.sps[1])
            list(map(lambda x: x.close(), self.allspsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
