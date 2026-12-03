import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_licensing_nat,
    pytest.mark.test_licensing_app_talk_to_portal_without_mgmt0
]
class LicensingAppTalkToPortalWithoutMgmt0(TestCase):
    """
    vxoa-3550:Licensing - Validate appliance can talk to portal without mgmt0
    author: xkong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.portal_host = self.drive_data['portal_host'][1]
        self.portal_host_ip = self.__getIPbyDomainName(sess=self.spsessions[0], domain_name=self.portal_host)
        self.vxa_NAT_ip = self.drive_data['systest2_vxa_NAT_config'][0]
        self.macAddr = None

        self.dns_ip = self.drive_data['dns_ip'][0]
        self.mgmt0_old = self.sps[0]["mgmt_addr"]

    def __getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        if re.match(ipPattern, domain_name):
            return domain_name
        else:
            output = sess.execute("ping %s -c 3" % domain_name)
            ret = re.findall(ipPattern, output)
            if len(ret) > 0:
                return ret[0]
            else:
                return domain_name

    def test_LicensingAppTalkToPortalWithoutMgmt0(self):
        self.__getMgmt0MacAddr()

        #set mgmt0 mac address unassigned
        self.__DisableMgmt0()

        self.step.genStep("Change the session from appliance A to NAT A")
        time.sleep(20)
        list(map(lambda x: x.close(), self.spsessions))
        self.sps[0]["mgmt_addr"] = self.vxa_NAT_ip
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Configure DNS in NAT A")
        self.spsessions[0].execute('ip name-server %s' % (self.dns_ip))
        self.spsessions[0].execute('wr mem')
        time.sleep(10)

        #After int mgmt0 shutdown of appliance a,we need to login NAT to verify below steps
        self.step.genStep("Get the default data from Rest API")
        json_data = applianceGet(RestURL.SPPORTAL_CONFIG)
        self.step.genInfo(json_data)
        if json_data['host'] != self.portal_host_ip:
            # "primaryIp": "<redacted-ip>","primaryPort": 443,"helpEnabled": false
            json_data['primaryIp'] = self.portal_host_ip
            json_data['primaryPort'] = 443
            json_data['helpEnabled'] = 'false'
            appliancePost(RestURL.SPPORTAL_CONFIG, json_data)
            time.sleep(10)
        assert_true(self.__checkConnectivityStatus())

        self.step.genStep("Verify appliance can talk to portal without mgmt0")
        new_json_data = applianceGet(RestURL.SPPORTAL_CONNECTIVITY)
        assert_true(new_json_data['portalExt']['connectionStatus'] == 1)
        assert_true(new_json_data['portalExt']['lastOk'] != 0)

    def __checkConnectivityStatus(self):
        for i in range(15):
            self.step.genStep('Loop [%s]----Verify lastInterface ip is not original mgmt0' % (i))
            json_data = applianceGet(RestURL.SPPORTAL_CONNECTIVITY)
            self.step.genInfo('Expected data ->lastPortalIp is %s and lastInterface is not %s' % (self.portal_host_ip, self.sps[0]["mgmt_addr"]))
            self.step.genInfo('Actual data ->lastPortalIp : %s and lastInterface is %s' % (json_data['portalExt']['lastPortalIp'], json_data['portalExt']['lastInterface']))
            if json_data['portalExt']['lastPortalIp'] == self.portal_host_ip and json_data['portalExt']['lastInterface'] != self.sps[0]["mgmt_addr"]:
                return True
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return False

    def __getMgmt0MacAddr(self):
        initList = self.sps[0]['init_script'].split('\r\n')
        for initEle in initList:
            tmpMacAddr = re.findall(r"interface mgmt0 mac address (.*)", initEle)
            if tmpMacAddr != []:
                self.macAddr = tmpMacAddr[0]
                break
        self.step.genStep("Get mgmt0 mac address %s" %(self.macAddr))

    def __DisableMgmt0(self):
        self.step.genStep("Use CLI command to set mgmt0 mac address unassigned")
        self.spsessions[0].execute('no int mgmt0 dhcp')
        self.spsessions[0].execute('no int mgmt0 mac address')
        self.spsessions[0].execute('int mgmt0 shutdown')
        self.spsessions[0].execute('wr mem')
        self.spsessions[0].execute('reboot')
        time.sleep(120)

    def __restoreMgmt0(self):
        self.step.genStep("Use CLI command to set mgmt0 mac address")
        self.spsessions[0].execute('int mgmt0 dhcp')
        self.spsessions[0].execute('interface mgmt0 mac address %s'%(self.macAddr))
        self.spsessions[0].execute('no int mgmt0 shutdown')
        self.spsessions[0].execute('wr mem')
        self.spsessions[0].execute('int mgmt0 dhcp renew')
        self.spsessions[0].execute('reboot')
        time.sleep(200)

    def __restoreDNS(self):
        self.step.genStep("Use CLI command to restore dns")
        self.spsessions[0].execute('no ip name-server %s' % (self.dns_ip))
        self.spsessions[0].execute('wr mem')
        time.sleep(60)

    def tearDown(self):
        try:

            self.__restoreDNS()
            self.__restoreMgmt0()
            self.sps[0]["mgmt_addr"] = self.mgmt0_old
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
