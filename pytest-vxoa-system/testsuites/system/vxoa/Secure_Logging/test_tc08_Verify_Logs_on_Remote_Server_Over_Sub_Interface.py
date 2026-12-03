import lab_credentials
import pytest
import copy
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.Automated,
    pytest.mark.systemtest_secure_logging,
    pytest.mark.test_tc08_Verify_Logs_on_Remote_Server_Over_Sub_Interface
]
class Test_tc08_Verify_Logs_on_Remote_Server_Over_Sub_Interface(systemVxoaSecureLoggingTemp, TestCase):

    """
    VXOA-63868: test_tc08_Verify_Logs_on_Remote_Server_Over_Sub_Interface
    author: <redacted>
    Categiry/Group: systemtest_secure_logging
    Feature: Secure Logging
    Supported version: <redacted-ip>

    Testcases Covered:
    1. Verify the logs on the remote server after modifying the protocol config on the fly
    2. Verify the logs on the remote server after modifying the port config on the fly
    3. Verify the logs on the remote server after modifying the severity config on the fly
    4. Verification of logs on the remote server when source interface flap
    5. Verification of logs on the remote server when Servers are reachable on LAN interfaces
    6. Verification of logs on the remote server when Servers are reachable on WAN interfaces
    """

    def init(self):
        assert_true(self.beyond9200, "Feature not supported in this version, exiting")
        assert_true(self.gms_beyond_9200, "Feature not supported in this version, exiting")

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['a', 'b', 'c', 'd']
        self.sps = []
        for sp in self.sp_names:
            self.sps.append(ApMgmGlobals.getApplianceByIndex(sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9110 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9200 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')

        self.init()
        self.tg_names = ['tga', 'tgb', 'tgc', 'tgd']
        if self.tg_names:
            self.tgs = createSpecificTgInfos(tgs_name=self.tg_names, params_match_rule='full')

        self.remoteserverIP = self.drive_data['remoteserverIp']
        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getAllApplianceID()
        self.sp1wan0 = self.tb_para["ecva-wan0-ip"]
        self.sp1lan0 = self.tb_para["ecva-lan0-ip"]
        self.tgaeth1 = self.tb_para["tga-eth1"]
        self.wanem1_eth1 = self.tb_para["wanem-eth1"]
        self.wanem1_eth2 = self.tb_para["wanem-eth2"]
        self.prefix = ".0/24"
        self.wanemsessions = createWanemCliSession()
        self.remote_logging = [{
            "ip": self.tgaeth1,
            "self": {
                "fac": "all",
                "min_severity": self.drive_data['logging_severity_level'][7],
                "port": self.drive_data['tcp_ports'][0],
                "protocol": self.drive_data['protocol'][1],
                "sslCert": None,
                "sslCertState": None,
                "verifyServerCertificate": False
            }
        }]
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.all_segments = self.drive_data['all_segments']
        self.acl_name = "test_Log"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        # Overlay
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.step.genStep('Push labels')
        #self.gmsrest.pushLabels()

        self.vlan_id = 10
        self.lanInterfaceName = "lan0"
        tg_ip_subnet = '.'.join(re.split(r'\.', self.tgaeth1)[0:2])
        self.tg_vlan_ip=str(tg_ip_subnet)+'.'+str(self.vlan_id)+'.20'
        self.broadcast_ip='.'.join(re.split(r'\.', self.tgaeth1)[0:3])+'.255'
        self.lan_vlan_ip=str(tg_ip_subnet)+'.'+str(self.vlan_id)+'.'+'10'


    def test_tc08_Verify_Logs_on_Remote_Server_Over_Sub_Interface(self):
        self.systemVxoaSecureLoggingTemp()
        sp = self.sps[0]
        self.step.genInfo("=========================================================================================")
        self.step.genInfo('Verify the logs for all severity level when protocol selected as TCP with default port %s' %self.drive_data['tcp_ports'][0])
        self.step.genInfo("=========================================================================================")
        self.configPortOnServer(protocol="tcp",sess=self.tgs[0]['tgsess'], port=self.drive_data['tcp_ports'][0])
        self.step.genInfo(self.remote_logging)
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(5)
        self.verifylogging(session=self.tgs[0]['tgsess'])
        self.step.genInfo("Clear logs")
        self.clearLogs()

        self.step.genInfo("=========================================================================================")
        self.step.genInfo('Create sub interface on the appliance with vlan id %s'%self.vlan_id)
        self.step.genInfo("=========================================================================================")

        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        self.configureSubInterfaceFromAppliance(json_data=json_data, interface_name=self.lanInterfaceName,
                                                vlan_id=self.vlan_id,vlan_int_ip=self.lan_vlan_ip )
        self.clearLogs()
        self.tgs[0]['tgsess'].execute("vconfig add eth1 %s"%self.vlan_id)
        self.tgs[0]['tgsess'].execute(("ifconfig eth1.%s %s netmask 255.255.255.0 broadcast %s up")%(self.vlan_id,self.tg_vlan_ip,self.broadcast_ip))
        time.sleep(20)

        self.remote_logging[0]["ip"] = self.tg_vlan_ip
        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.sps[0])
        mgmt_json_data['syslogd']['srcinf'] = self.lanInterfaceName+'.'+str(self.vlan_id)
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[0])
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, sp)
        time.sleep(10)
        self.verifylogging(session=self.tgs[0]['tgsess'])

        self.tgs[0]['tgsess'].execute("ip link del eth1.%s"%self.vlan_id)
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, sp)





