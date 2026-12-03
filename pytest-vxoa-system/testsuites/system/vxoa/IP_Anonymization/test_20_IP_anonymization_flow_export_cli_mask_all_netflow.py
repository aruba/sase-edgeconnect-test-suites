import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_ip_anonymization_temp import SystemVxoaIPAnonymizationTemp

pytestmark = [
    pytest.mark.IP_Anonymization,
    pytest.mark.IP_Anonymization_flow_export,
    pytest.mark.test_20_IP_anonymization_flow_export_cli_mask_all_netflow
]
class Test20IPAnonymizationFlowExportCLIMaskAllNetflow(SystemVxoaIPAnonymizationTemp,FlowExport, TestCase):
    """
     Testcase for ip anonymization of netflow flow export on remote server mask all.
    Description:ip anonymization of netflow flow export on remote server mask all.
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
        self.mask=0
        self.masked_ips=[("0.0.0.0"),("0.0.0.0")]
        self.collector_type="netflow5"
        # self.createBIO(BIOdetail=self.biodetail)
        # self.applyBIO()


    def test_20_IP_anonymization_flow_export_cli_mask_all_netflow(self):
        self.step.genInfo("starting IP Anonymization with mask:%s" % self.mask)
        # self.config_flowExport(ipaddr=self.remote_rec,collector_type=self.collector_type,mask=self.mask,lan_rx=True)
        self.config_ip_anonymization_from_cli_flow_export(rec=self.remote_rec, sess=self.allspsessions[1],
                                                          mask=self.mask,collector=self.collector_type,
                                                          traffic='lan-rx')
        self.step.genStep("Start packet capture on collector[TGA]")
        self.start_tshark(intf='eth0')
        self.step.genStep("Start traffic from tgb")
        self.sendallTraffic(src_ip=self.dst_tg_eth1_ip, dst_ip=self.src_tg_eth1_ip, dst=self.src_tg_name,
                            src=self.dst_tg_name)
        time.sleep(250)
        self.step.genStep("Stop packet capture on collector[TGA]")
        self.stop_tshark()

        self.step.genInfo("Convert pcap file to json")
        jsonfile = self.tsharkobj.convertToJson()
        self.verify_ip_masking_in_exported_flows(session=self.src_tg_sess,masked_ips=self.masked_ips,jsonfile=jsonfile)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        try:
            self.abortTraffic(only_source=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.remove_flow_export()






