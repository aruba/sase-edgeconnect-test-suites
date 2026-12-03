import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials
from api.common.gmsdatabase import setGeoLocation
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_reproduce,
    pytest.mark.test_vxoa_52782_repro
]
class TestVxoa52782Repro(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """


    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.tun_cli = TunnelsCli()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in ['ecv1']]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gms = GmsTestGlobals.getGMSHost()
        self.gms_host = GmsTestGlobals.getGMSHost()
        self.gmssession = session.Gms_Shell(self.gms_host)
        self.pt_tunnel = ['z1', 'z2', 'z3']
        self.service = self.services = self.drive_data['service']
        self.service_id = self.drive_data['service_id']
        self.remote_ip = self.drive_data['zen']
        self.local_ip = [self.tb_params['ecv1-wan0-ip'], self.tb_params['ecv1-wan0-ip'], self.tb_params['ecv1-wan0-ip']]
        self.ike_identifier_remote = self.remote_ip

        self.ike_preshared_key = lab_credentials.get('ipsec_psk')
        self.ike_auth = 'sha1'
        self.ike_encryption = 'aes256'
        self.ike_dh = '2'
        self.ike_lifetime = '1440'
        self.ike_dpd_delay = '300'
        self.ike_dpd_retry = '5'
        self.ipsec_auth = 'sha1'
        self.ipsec_encryption = 'aes256'
        self.ipsec_pfs_enable = False
        self.ipsec_pfs = '14'
        self.ipsec_replay = '1024'
        self.ipsec_lifetime = '480'
        self.ipsec_lifebytes = '0'
        self.ipsec_encryption = 'null'
        self.ike_identifier_type = 'ufqdn'
        self.ike_identifier = ['<redacted-email>', '<redacted-email>', '<redacted-email>']
        self.ike_mode = 'aggressive'
        self.ike_version = os.environ['IKE_VERSION'] if "IKE_VERSION" in os.environ else '1'
        self.zscaler_interace_labels = ['3']
        self.pt_tunnel_max_bw_auto = True
        self.pt_tunnel_max_bw = 4000
        self.ol = {"name": "vxoa_52782_repro",
                             "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []},
                             "match": {"interfaceLabel": "4"},
                             "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}},
                             "internetPolicy": {"policyList": ["sp_zscaler", self.service_id[0], self.service_id[1], self.service_id[2], "backhaul_via_overlay"],
                                                "localBreakout": {"primary": [], "backup": []}}}
        self.third_tunnel_name = ["ThirdParty_Zscaler_LTE_Primary_Z1", "ThirdParty_Zscaler_LTE_Primary_Z2"]
        self.zscaler_local_ips = [self.tb_params['ecv1-wan0-ip'], self.tb_params['ecv1-wan0-sub-ip']]
        self.beyond820 = compareApplianceVersion(self.spsessions[0], '8.2.0')
        self.skip_errors = True

    def upgradeToSpecifiedGMSVersion(self, specified_version='8.7.0.40449', parameter='-b 8.5.7.40061'):
        self.step.genStep("Install Orchestrator with version %s using cmd." % specified_version)
        self.gms = GmsTestGlobals.getGMSHost()
        cmd = "sshpass -p <set-gms-root-password> ssh root@%s /root/dailyupdate.sh -j " \
              "http://mi3/builds/releases/gms/%s/Orchestrator%s.gip %s >/dev/null" % (self.gms['mgmt_addr'],
                                                                                      specified_version,
                                                                                      specified_version,
                                                                                      parameter)
        os.system(cmd)
        assert_true(self.getGMSInstallStatus(specified_version))

    def upgradeToSpecifiedGMSVersionDirectly(self, specified_version='8.8.5.40055', parameter='-d'):
        self.step.genStep("Install Orchestrator with version %s using cmd directly." % specified_version)
        cmd = "sshpass -p <set-gms-root-password> ssh root@%s /root/dailyupdate.sh -j " \
              "http://mi3/builds/releases/gms/%s/Orchestrator%s.gip %s >/dev/null" % (self.gms['mgmt_addr'],
                                                                                      specified_version,
                                                                                      specified_version,
                                                                                      parameter)
        os.system(cmd)
        assert_true(self.getGMSInstallStatus(specified_version))

    def getGMSInstallStatus(self, version):
        for i in range(10):
            self.step.genInfo("==============Try %s===============" % int(i + 1))
            self.step.genInfo("Wait for 30 seconds.")
            time.sleep(30)
            response = self.gmssession.execute("/home/gms/gms/gmsadmin status")
            self.step.genInfo(response)
            act_version = GmsTestGlobals.getGMSVersion()
            if version in act_version or "GMS Server is up and servicing requests." in response:
                return True
            else:
                continue
        return False

    def verifyResults(self):
        result1 = self.spsessions[0].execute("show tunnel brief")
        result2 = self.spsessions[0].execute("tunbug yp")
        result3 = self.spsessions[0].execute("tunbug yt")

    def verifyVxoaVersion(self):
        release = applianceGet(RestURL.SYSTEM_INFO)['release']
        self.step.genStep("Verify appliance is upgraded to expected version. Exp: %s, act: %s." % (release, self.build))
        assert_true(self.build in release)

    def test_vxoa_52782_repro(self):
        # Install Orch 8.7.0, VXOA <redacted-ip>
        self.build = getImages(branch=(lab_credentials.get('ip_0365')), num=1)[0]
        self.upgradeToSpecifiedGMSVersion()
        self.gms_rest.upgradeAppliances(version=self.build, url=True)
        self.verifyVxoaVersion()
        self.addLabels()

        # Add peer names
        self.setService(self.services)
        self.deleteTunnel()
        time.sleep(5)
        self.createPtTunnel()
        self.verifyTunnelUp()

        # Configure Zscaler Cloud
        self.enableMultipleOrchForOneZscaler()
        self.addZscalerSubscription()
        self.setOrchestratorZscalerInterfaceLabels()

        self.nepk = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[0]['name']][0][
            'id']
        setGeoLocation(self.nepk)

        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()
        self.verifyZscalerVpnCredentialLocationDeployed()
        self.verifyZscalerTunnelsState()

        self.verifyResults()

        # Upgrade GMS
        self.upgradeToSpecifiedGMSVersionDirectly()
        self.verifyZscalerVpnCredentialLocationDeployed()
        self.verifyZscalerTunnelsState()

        self.verifyResults()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gms_rest.removeApplyOverlay()
            self.gms_rest.delOverlays()
            self.restoreMultipleOrchForOneZscaler()
            self.deleteZscalerSubscription()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
