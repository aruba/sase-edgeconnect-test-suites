import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.datapath_dhcprelay_teardown,
    pytest.mark.skip()
]
class TestDhcpRelayTeardown(TestCase):
    """
    vxoa-3562:Tear down
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.gmsrest = GmsRest()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_DhcpRelayTeardown(self):
        self.step.genStep("Change eth1 on tgb back to static ip configuration.")
        response = self.tgs[1]['tgsess'].execute("ifconfig eth1")
        mac = re.findall(r'HWaddr (.*)', response)[0]
        self.__enableStaticInterface(tg=self.tgs[1], ip=self.tb_para["TG2_DPIP"], mac=mac.strip())
        response = self.tgs[1]['tgsess'].execute("service network restart")

        self.step.genStep("Stop dhcp service on tga.")
        self.tgs[0]['tgsess'].execute("mv -f /etc/dhcpd.conf.bak /etc/dhcpd.conf")
        self.tgs[0]['tgsess'].execute("service dhcpd stop")

        self.step.genStep("Set dhcp relay on spb to none.")
        json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        self.step.genInfo(json_data)
        if "dhcpd" in list(json_data["modeIfs"][0]["applianceIPs"][0].keys()):
            json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["type"] = "none"

            ret = appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")
            self.step.genInfo(ret)

        self.step.genStep("Restore default route on spb.")
        # Nothing here?
        #gateway = self.getGateway(tgsession=self.tgs[0]["tgsess"])
        #self.spsessions[1].execute("ip default-gateway %s mgmt0" % gateway)
        self.__rebootToInitConfiguration()

    def __rebootToInitConfiguration(self):
        self.step.genStep("Reboot appliance.")
        self.spsessions[1].execute("reboot empty-db")
        assert_true(session.waitForAppliancesToReboot([self.spsessions[1]]))
        self.spsessions[1].close()

        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        self.spsessions[1] = ApplianceSession(self.sps[1])

        list(map(lambda x: self.spsessions[1].execute(x), self.sps[1]['init_script'].split('\r\n')))
        self.spsessions[1].execute('write memory')
        self.step.genStep("Reboot appliance again.")
        self.spsessions[1].execute("reboot")
        assert_true(session.waitForAppliancesToReboot([self.spsessions[1]]))
        self.spsessions[1].close()

        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)
        self.spsessions[1] = ApplianceSession(self.sps[1])

    def __enableStaticInterface(self, tg=None, interfaceNO=1, ip=(lab_credentials.get('ip_0848')), mac=""):
        """
        Modify interface to use static ip configuration
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :param ip: static ip address
        :return:
        """
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth1")
        ifcfg_eth_content_new.append("HWADDR=%s" % mac)
        ifcfg_eth_content_new.append("BOOTPROTO=none")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append("IPADDR=%s" % ip)
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("USERCTL=no")
        ifcfg_eth_content_new.append("PEERDNS=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))

    def tearDown(self):
        try:
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
