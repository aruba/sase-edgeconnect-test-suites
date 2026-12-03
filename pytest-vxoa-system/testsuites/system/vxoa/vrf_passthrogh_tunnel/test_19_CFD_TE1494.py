import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_PassThroughTunnels,
    pytest.mark.test_19_CFD_TE1494
]
class test_19_CFD_TE1494(SystemVrfPassThroughTunnelTemp, TestCase):
    """
        author: vasundhara

    Category/group:Passthrough_Tunnels
    Task-id : TE1494
    Bug-id : VXOA-81679
    Steps to Reproduce:

    1.Configure EdgeHA between ECVA1 and ECVA2.
    2.Set ECVA1 as the VRRP Master.
    3.Configure IPSLA (as shown in the screenshot).
    4.Start traffic from TGA1 to TGB1.
    5.Reboot the ECVA1 appliance. The traffic will fail over from ECVA1 to ECVA2.
    6.Once ECVA1 is back online, the traffic will switch back from ECVA2 to ECVA1.

    Initially, the traffic flows over the overlay tunnels, but later it switches to the underlay tunnels and remains on the underlay tunnel.
    author: vasundhara
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.rest = GmsRest()
        self.sp_name = [self.sps[0]['name'], self.sps[1]['name']]
        logger.info(self.sp_name)
        self.nepk2 = self.rest.getAppliancesNepk(self.sp_name[1])
        self.nepk1 = self.rest.getAppliancesNepk(self.sp_name[0])

    def test_19_CFD_TE1494(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp3, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][0]], vrfs=["Default"], zones=["Default"])
        self.createBIO_vrf()
        rest = GmsRest()
        wanLables = rest.getWANLabels()
        if 'MPLS1' in wanLables:
            self.create_label(type="wan", name="MPLS1")
        elif 'MPLS2' in wanLables:
            self.create_label(type="wan", name="MPLS2")
        elif 'INET1' in wanLables:
            self.create_label(type="wan", name='INET1', active=True, topology=0)

        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0",sp=self.sps[2],lable="MPLS1",type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[2], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")

        self.createHAgroup(HAdetail=None, appliance1=self.sp1['name'], appliance2=self.sp2['name'])
        self.step.genStep('Configure VRRP on appliance on spa(master) and spb(backup).')
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                       "interface lan0 vrrp 50 admin up",
                       "interface lan0 vrrp 50 priority 128"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[0].execute(cmd)
        vrrp_cmds_spb = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_0700')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 118"]
        for cmd in vrrp_cmds_spb:
            self.spsessions[1].execute(cmd)

        self.step.genStep("Configure IP SLA on appliance.")
        self.step.genStep("Configure IPSLA on appliance A ")
        tmp = getGmsRestSession(GmsRestURL.GMS_IPSLA)
        self.step.genStep('Add IP SLA rule for VRRP monitor on appliance.')
        config = {
            "MGR_vrrp-monitor_233": {
                "mgrName": "MGR_vrrp-monitor_233",
                "operation": {
                    "OPR_vrrp-monitor_234": {
                        "type": "vrrp-monitor",
                        "port-name": "lan0"
                    }
                },
                "upAction": "def-subnet",
                "downAction": {
                    "DN_ACTION_subnet-metric_235": {
                        "type": "subnet-metric",
                        "delta": "5"
                    }
                },
                "enable": True,
                "enabeStr": "Yes",
                "comment": "",
                "interval": "1",
                "gms_marked": False
            },
            "MGR_ip-monitor_om_passThrough_231": {
                "operation": {
                    "OPERATION_om_passThrough_231": {
                        "type": "ip-monitor",
                        "ka": "1",
                        "ip-monitor-ip": ("%s," + lab_credentials.get('ip_0385') + "," + lab_credentials.get('ip_0383')) % lab_credentials.get('ipsla_host'),
                        "up-thresh": "3",
                        "dn-thresh": "30",
                        "port-label": "INET1",
                        "sample-int": "300",
                        "loss-up-thresh": "0",
                        "loss-dn-thresh": "0",
                        "rtt-up-thresh": "0",
                        "rtt-dn-thresh": "0",
                        "metric-combination": "metric-or",
                        "force-dns": "false"
                    }
                },
                "upAction": {
                    "UP_ACTION_tun-up_om_passThrough_231": {
                        "type": "tun-up",
                        "tun-alias": "Passthrough_INET1_Testol01"
                    }
                },
                "downAction": {
                    "DN_ACTION_tun-dn_om_passThrough_231": {
                        "type": "tun-dn",
                        "tun-alias": "Passthrough_INET1_Testol01"
                    }
                },
                "enable": True,
                "comment": "generated by overlay manager",
                "interval": "30",
                "gms_marked": True
            }
        }

        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepk1, config)
        self.step.genStep("Create IPSLA by GMS Response: %s" % ret)

        self.step.genStep("Configure IPSLA on appliance b")
        tmp = getGmsRestSession(GmsRestURL.GMS_IPSLA)
        self.step.genStep('Add IP SLA rule for VRRP Ping monitor on appliance.')
        json_data = {}
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepk2, json_data)
        self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)
        json_data = {"MGR_http-monitor_2":{"operation":{"OPR_http-monitor_3":{"type":"vrrp-monitor","port-name":"lan0"}},"upAction":"def-subnet","downAction":{"DN_ACTION_subnet-adv_4":{"type":"subnet-metric","delta":"5"}},"enable":True,"comment":"","interval":"1","gms_marked":False}}
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepk2, json_data)
        self.step.genStep("Create IPSLA by GMS Response: %s" % ret)


        time.sleep(60)  # to let tunnels up
        self.step.genStep("Reset flows before sending Traffic")
        self.resetFlows()

        self.step.genStep("Send non-internet traffic from tga to tgb")
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'],
                            src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        self.step.genStep("Expected flow")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Testol01'
             }
        ]
        self.step.genStep("Verifying flows")
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], sp=self.sp1, port='0', multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Reboot the ECVA1 appliance.")
        self.spsessions[0].execute('reboot')
        self.step.genStep("Wait 150 seconds to reboot appliance")
        time.sleep(150)
        self.step.genStep("Regain appliance session")
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Send non-internet traffic from tga to tgb")
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'],
                            src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])

        self.step.genStep("Verifying flows")
        time.sleep(10)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], sp=self.sp1,
                                  port='0', multiple_details=True, expected_flow_details=expected_flow_details))

        self.deleteHAgroup(ha_interface='lan1')

        self.step.genStep("delete vrrp on ecva,ecvb")
        appliancePostBySp("vrrp", data=[], sp=self.sps[0])
        appliancePostBySp("vrrp", data=[], sp=self.sps[1])

        self.gmsrest.removeApplyOverlay()

    def deleteHAgroup(self, ha_interface='lan1'):

        self.step.genStep("Deleting HA group")
        HAdetail = {}
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1))
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2))
        self.old_app1_deployment = copy.deepcopy(app1_deployment)
        self.old_app2_deployment = copy.deepcopy(app2_deployment)
        index1 = []
        for ind, interface in enumerate(app1_deployment["modeIfs"]):
            if interface['ifName'] == ha_interface:
                index1.append(ind)
        [self.old_app1_deployment['modeIfs'].pop(x) for x in index1[::-1]]
        index2 = []
        for ind, interface in enumerate(app2_deployment["modeIfs"]):
            if interface['ifName'] == ha_interface:
                index2.append(ind)
        [self.old_app2_deployment['modeIfs'].pop(x) for x in index2[::-1]]
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk1), self.old_app1_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(self.nepk2), self.old_app2_deployment)
        time.sleep(60)
        postGmsRestSession(GmsRestURL.HAGROUPS, HAdetail)
        self.step.genInfo("HA group deleted")



    def tearDown(self):
        try:
            self.step.genStep("Abort Traffic")
            self.abortTraffic()
            json_data = {}
            ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepk1, json_data)
            self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)
            ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % self.nepk2, json_data)
            self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)
            self.deletePassthroughTunnel(self.tunnel)
            self.deleteHAgroup(ha_interface='lan1')
            self.step.genStep("delete vrrp on ecva,ecvb")
            appliancePostBySp("vrrp", data=[], sp=self.sps[0])
            appliancePostBySp("vrrp", data=[], sp=self.sps[1])
            self.gmsrest.removeApplyOverlay()
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)









