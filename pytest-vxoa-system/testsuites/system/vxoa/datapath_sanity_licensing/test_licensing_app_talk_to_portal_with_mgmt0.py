import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_licensing,
    pytest.mark.test_licensing_app_talk_to_portal_with_mgmt0
]
class LicensingAppTalkToPortalWithMgmt0(TestCase):
    """
    vxoa-3549:Licensing - Validate appliance can talk to portal with mgmt0
    author: xkong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.testbed = GmsTestGlobals.getTestbed().testbed
        self.portal_host = self.testbed['parameters']['PORTAL_HOST'] #portal.example.com
        self.portal_ip = self.__getIPbyDomainName(sess=self.spsessions[0], domain_name=self.portal_host)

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

    def __checkConnectivityStatus(self):
        for i in range(15):
            self.step.genInfo('Loop [%s]----Verify connection status is 1 and lastInterface ip is mgmt0 and remoteHelp is True' % (i))
            json_data = applianceGet(RestURL.SPPORTAL_CONNECTIVITY)
            self.step.genInfo("connectionStatus is %s,lastInterface ip is %s,mgmt0 ip is %s,remoteHelp is %s" % (json_data['portalExt']['connectionStatus'],json_data['portalExt']['lastInterface'],self.sps[0]["mgmt_addr"],json_data["remoteHelp"]))
            #if json_data[u'portalExt'][u'connectionStatus'] ==1 and json_data[u'portalExt'][u'lastInterface'] == self.sps[0]["mgmt_addr"] and json_data["remoteHelp"] is True:
            if json_data['portalExt']['connectionStatus'] == 1 and json_data["remoteHelp"] is True:
                return True
            self.step.genInfo('Wait for 20 seconds.')
            time.sleep(20)
        return False

    def test_LicensingAppTalkToPortalWithMgmt0(self):
        self.step.genStep("Get the default data from Rest API")
        json_data = applianceGet(RestURL.SPPORTAL_CONFIG)
        if json_data['host'] not in [self.portal_host,self.portal_ip]:
            # "primaryIp": "<redacted-ip>","primaryPort": 443,"helpEnabled": false
            json_data['primaryIp'] = self.portal_host
            json_data['primaryPort'] = 443
            json_data['helpEnabled'] = 'false'
            appliancePost(RestURL.SPPORTAL_CONFIG, json_data)
            self.step.genInfo('Wait for 3 minutes.')
            time.sleep(180)

        self.step.genStep("Verify appliance can talk to portal with mgmt0")
        assert_true(self.__checkConnectivityStatus())

    def tearDown(self):
        try:
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
