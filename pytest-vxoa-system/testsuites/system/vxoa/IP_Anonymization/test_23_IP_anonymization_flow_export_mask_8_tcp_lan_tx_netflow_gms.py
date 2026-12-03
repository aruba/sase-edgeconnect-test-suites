import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_ip_anonymization_temp import SystemVxoaIPAnonymizationTemp

pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_flow_export,
    pytest.mark.test_22_IP_anonymization_flow_export_mask_16_tcp_lan_tx_netflow_gms
]
class Test22IPAnonymizationFlowExportMask16TCPLANTxNetFlowGMS(SystemVxoaIPAnonymizationTemp,FlowExport, TestCase):
    """
    Testcase for ip anonymization of netflow flow export on remote server mask 8.
    Description:ip anonymization of netflow flow export on remote server mask 8.
    Supported Version: <redacted-ip>+
    Config: Flow export Enable ip anonymization and subnet value to mask, Configure
            remotereceviers,facility and protocol
    author: jkumar
    Feature: IP Anonymization.
    steps:
    1.Configure and verify flow export and remote receivers.
    2.Start capture using tshark, Send traffic from tg to tg.
    3.stop capture convert it to JSON.
    4.Verify the IP Masking on remote server.
    """
    def setUp(self):
        self.init()
        self.remote_rec = self.remote_rec_1
        # self.dst_ip="<redacted-ip>"
        self.mask=8
        self.masked_ips=[(lab_credentials.get('ip_0449')),(lab_credentials.get('ip_0449'))]
        self.collector_type = "netflow5"

    def test_23_IP_anonymization_flow_export_mask_16_tcp_lan_tx_netflow_gms(self):
        self.step.genInfo("starting IP Anonymization with mask:%s" % self.mask)
        # self.config_flowExport(ipaddr=self.remote_rec,collector_type=self.collector_type,mask=self.mask,lan_tx=True)
        self.config_flow_export_netflow_gms(remote_rec=self.remote_rec,lan_tx=True,collector_type1=self.collector_type,mask=self.mask)
        self.step.genStep("Start packet capture on collector[TGA]")
        self.start_tshark(intf='eth0')
        self.step.genStep("Start traffic from tgb")
        self.sendallTraffic(src=self.src_tg_name, dst=self.dst_tg_name, tcp_ports=self.ports[1:], ping=False,
                            src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        time.sleep(200)
        self.step.genStep("Stop packet capture on collector[TGA]")
        self.stop_tshark()

        self.step.genInfo("Convert pcap file to json")
        jsonfile = self.tsharkobj.convertToJson()
        self.verify_ip_masking_in_exported_flows(session=self.src_tg_sess,masked_ips=self.masked_ips,jsonfile=jsonfile)
        self.step.genInfo("Reboot the appliance and check for persistancy")
        self.allspsessions[1].execute("reboot")
        time.sleep(120)
        self.allspsessions = []
        self.spsession = {}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.step.genStep("Start packet capture on collector[TGA]")
        self.start_tshark(intf='eth0')
        self.step.genStep("Start traffic from tgb")
        self.sendallTraffic(src=self.src_tg_name, dst=self.dst_tg_name, tcp_ports=self.ports[1:], ping=False,
                            src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        time.sleep(200)
        self.step.genStep("Stop packet capture on collector[TGA]")
        self.stop_tshark()

        self.step.genInfo("Convert pcap file to json")
        jsonfile = self.tsharkobj.convertToJson()
        self.verify_ip_masking_in_exported_flows(session=self.src_tg_sess, masked_ips=self.masked_ips,
                                                 jsonfile=jsonfile)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        # self.removeBIO()
        try:
            self.abortTraffic()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_flow_export()







