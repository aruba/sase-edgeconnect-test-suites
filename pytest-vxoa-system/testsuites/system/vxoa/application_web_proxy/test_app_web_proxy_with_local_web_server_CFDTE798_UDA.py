import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_app_web_proxy,
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_local_web_server_CFD_TE798UDA
]
class TestWebProxyWithLocalWebServerCFDTE798(SystemVxoaTemp, TestCase):
    """
    CFD: TE-798, VXOA-57299: UDA hitting default overlay after upgrade and not bulk apps
    Pre-requesite : tinyproxy service should be active and running on tga.
    author: Daneswari
    """
    def init(self):
        self.local_app = "TGA (compound)"
        self.app_name = "TGA"
        self.application_id = 1000
        self.port = 80
        self.overlay_name_1 = "BulkApps"
        self.overlay_name_2 = "Default"
        self.tgb_ip = self.tb_para['TG2_DPIP']  #<redacted-ip>
        self.tga_ip = self.tb_para['TG1_DPIP'] #<redacted-ip>
        self.flow_count = 2  #http and https but due to overlay acl it will come as tcp and port 80 and application TGA(compound).
        self.flow_index = 0

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb', 'tga2'])
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tgb = self.tgs_info[1]  # Traffic Server B
        self.tga2 = self.tgs_info[2]  # Traffic Client A2
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.localproxyhost = self.tga['datapath_ip']  # tga as local proxy server, tga-eth1
        self.init()

    def configureOverlay(self):
        deleteTunnel(self.spsessions)
        self.step.genStep("Add a new overlay '%s', '%s' and apply it to appliances." % (self.overlay_name_1, self.overlay_name_2))
        data = [{"name": self.overlay_name_1, "match":{"overlayAcl": "{\"data\":{\"Overlay_"+self.overlay_name_1+"\":{\"entry\":{\"1000\":{\"either_ip\":\""+self.localproxyhost+"/24\",\"protocol\":\"tcp\",\"either_port\":\""+str(self.port)+"\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": []},
                "overlayFallbackOption": "1"
                },
                {"name": self.overlay_name_2, "match": {
                         "overlayAcl": "{\"data\":{\"Overlay_"+self.overlay_name_2+"\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": []},
                "overlayFallbackOption": "1"
                }]
        for ol in data:
            self.ol_id = self.gmsrest.addOverlay(ol)
            self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
            self.step.genStep("Wait for 15 secs.")
            time.sleep(15)
    def add_compund_app_definition(self, name, ip, port):
        """

        :param name:
        :param ip:
        :param port:
        :return:
        """
        #APP_DEFINITION_COMPOUND_POST
        data = {
            "name": name,
            "description": "",
            "confidence": 100,
            "disabled": False,
            "protocol": "",
            "either_port": str(port),
            "src_port": "",
            "dst_port": "",
            "either_ip": ip+"/32", #"<redacted-ip>/32"
            "src_ip": "",
            "dst_ip": "",
            "either_dns": "",
            "src_dns": "",
            "dst_dns": "",
            "either_geo": "",
            "src_geo": "",
            "dst_geo": "",
            "either_service": "",
            "src_service": "",
            "dst_service": "",
            "vlan": "",
            "dscp": "",
            "id": self.application_id
        }
        self.step.genStep('Adding application definition' + self.local_app)
        postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % self.application_id, data)

    def del_compund_app_definition(self):
        self.step.genStep('Delete added application definition')
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % self.application_id)

    def test_app_web_proxy_with_local_web_server_CFD_TE798UDA(self):
        self.configureOverlay()
        self.add_compund_app_definition(self.app_name, self.tga_ip, self.port)
        time.sleep(90)
        self.step.genInfo("Open port on tgb for the http connection to go through")
        self.tgb['tgsess'].execute(f"sudo python3 -m http.server {str(self.port)} &")
        self.step.genInfo('curl http://' + self.tga_ip + ' -x ' + self.tgb_ip + ':' + str(self.port))
        responce = self.tga['tgsess'].execute('curl http://' + self.tga_ip + ' -x ' + self.tgb_ip + ':' + str(self.port))
        self.step.genInfo('curl https://' + self.tga_ip + ' -x ' + self.tgb_ip + ':' + str(self.port))
        self.tga['tgsess'].execute('curl https://' + self.tga_ip + ' -x ' + self.tgb_ip + ':' + str(self.port))
        time.sleep(20)
        expected_flow_details_sp = [  # ecvb
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.overlay_name_1
             },
            {'section': 'AVC/DNS',
             'sub_section': 'Application',
             'flow_field': 'Application',
             'value': self.local_app
             }
        ]
        self.flow_index=1
        assert_true(
            self.verifyFlowDetail(dst_ip=self.tgb_ip, src_ip=self.tga_ip, sp=self.sps[1],ended_flow =True,
                                  port=self.port, multiple_details=True, expected_flow_details=expected_flow_details_sp))
        self.tgb['tgsess'].execute("pkill python3")

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.del_compund_app_definition()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.tgb['tgsess'].execute("pkill python3")
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
