import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
from templates.vxoa.system_vxoa_dhcp_server_temp_isc4_new import SystemVxoaDhcpServerISC4NewTemp

pytestmark = [
    pytest.mark.dhcp_options_pool_setup,
    pytest.mark.dhcp_options_pool
]
class TestVerifyDhcpServerAddressAssignmentSetup(SystemVxoaDhcpServerISC4NewTemp, DhcpHelpers, TestCase):
    """
    vxoa-3199:Set up: Configure dhcp server for appliances
    author: <redacted>
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.orig_deploymentjson = None
        self.orig_interfacecontent = None
        self.lanVlanId = 0
        self.reboot_required = False
        self.host = []
        self.staticIp = []
        self.staticMac = []
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond820 = compareApplianceVersion(self.spsessions[0], '8.2.0')
        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')
        self.beyond9010 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0387')))
        self.beyond9030 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390')))

        # Default Parameters Definition
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.lanVlan0Id = ''
        self.gw = ""
        self.dns = [(lab_credentials.get('ip_0385'))]
        self.ntpd = []
        self.mac = ""
        self.configDHCPViaOrch = False
        self.rangeStart = 100
        self.rangeEnd = 200
        self.lease = 3600
        self.tgInterface = 1
        self.deploymentjson_init = None
        self.interfacecontent_init = None
        self.max_bw = applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW']
        self.dhcp_options = []
        self.options_check = False
        self.acquired_ip_list = []
        self.nepk = None

        self.init()
        # self.mac = self.getMacAddress(self.interfaceName)
        self.defaultRoute = self.getDefaultRoute()
        self.lan_interface = self.drive_data['lan_interface']
        self.dhclient_lease_file = ["/var/lib/dhclient/dhclient--eth1.lease", "/var/lib/dhclient/dhclient-eth1.leases"]
        self.tgs[0]['tgsess'].execute("service dhcpd stop")
        self.tgs[1]['tgsess'].execute("service dhcpd stop")

        if self.beyond9010:
            self.__enableSubnetSharingAndAddLocal()
            #self.init()
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.all_segments)
            self.enableSubnetSharing_vrf(sps=self.sps)
            self.seg_id = self.get_segment_id(segment="Red")
            self.Update_vrf_deployment(self.sps[0], "lan0", self.seg_id)
            self.Update_vrf_deployment(self.sps[1], "lan0", self.seg_id)



    def __enableLocalSubnets(self, status='enable'):
        for sess in self.spsessions:
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)
        self.step.genInfo("Sleep 20 seconds.")
        time.sleep(20)

    def test_DhcpClientSetup(self):
        self.orig_interfacecontent = self.tgs[1]['tgsess'].execute(
            "cat /etc/sysconfig/network-scripts/ifcfg-%s" % self.interfaceName).splitlines()
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        self.indexes = ['a', 'b']
        list([appliancePostByIndex(RestURL.SYSTEM, subents, x) for x in self.indexes])


    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("%s" % ret)
            self.step.genStep("Restore TG network.")
            self.restoreTgNetwork(self.tgs[0], self.defaultRoute, self.orig_interfacecontent, self.interfaceNO,
                                  self.interfaceName)
            list([x.close() for x in self.spsessions])
            clearAllTgInfos(self.tgs)
            self.delete_segments()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
