import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_100_vlan_wan_as_dhcp_client
]
class TestVlanTrafficOn100VlanWanAsDHCPClient(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49495: Verify that with DHCP clients enabled on all 100 VLAN WAN clients, all of WAN interface gets DHCP address
    author: ytan
    """
    def test_vlan_100_vlan_wan_as_dhcp_client(self):
        self.systemVxoaVLANScalabilityTemp()

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps_name = ['a']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tg_names=[]
        self.tgs=[]
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spsessions[0].execute(("no subnet " + lab_credentials.get('ip_1412') + "/24 interface lan0 "))
        self.spsessions[0].execute(("subnet " + lab_credentials.get('ip_1412') + "/24 nexthop " + lab_credentials.get('ip_1411') + " interface lan0"))

        self.restoreInterfaces([self.spsessions[0]], [self.sps[0]])

        self.beyond8310 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0374')))
        self.max_vlan = 100
        if self.beyond8310:
            self.step.genInfo(("Only support 83 vlans since " + lab_credentials.get('ip_0374')))
            self.max_vlan = 70

        self.init()
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        self.skip_errors = True

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x or 'system routing' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,7))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')

    def systemVxoaVLANScalabilityTemp(self):
        self.removeRoutesOnWanEM()
        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan, start=131, interface_name="eth1", target="wanem")
        self.configDHCPServerWanEm(self.wanemsession, start=131, num=self.max_vlan)
        self.configWanEm(self.wanemsession, start=131, num=self.max_vlan)

        self.step.genStep('1. Configure 100 VLAN WAN interfaces on ECVA.')
        self.step.genStep('2. Enable DHCP Clients on all the WAN interfaces.')
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="wan2", num=self.max_vlan, start=131, appliance_name="spa")

        self.step.genStep('3. Verify the DHCP Client address info on all the interfaces.')
        self.verifyIPAddress(num=self.max_vlan, start=131)

    def verifyIPAddress(self, num=70, start=131):
        got_num=0
        no_ips=[]
        for vlan_id in range(start, start + num):
            output = self.spsessions[0].execute("_spsexec ifconfig wan2.%d" % vlan_id)
            for i in range(10):
                output = self.spsessions[0].execute("_spsexec ifconfig wan2.%d" % vlan_id)
                if "10.21.%d.10" % vlan_id not in output:
                    time.sleep(5)
                else:
                    got_num = got_num + 1
                    break
                if i == 9:
                    no_ips.append(str(vlan_id))

        self.step.genInfo("There is %d vlan interface got ip address,  vlan not got %s" % (got_num,str(no_ips)))
        for ip in no_ips:
            output = self.spsessions[0].execute("_spsexec ifconfig wan2.%s" % ip)
            if "10.21.%s.10" % ip in output:
                got_num = got_num + 1
        assert_true(got_num == num)

    def removeRoutesOnWanEM(self):
        output = self.wanemsession.execute("ip route")
        self.step.genInfo(output)
        for i in range(131,131+self.max_vlan):
            lines = output.splitlines()
            for line in lines:
                if "10.21.%d." % i in line:
                    self.step.genInfo("Will remove route: %s" % line)
                    self.wanemsession.execute("ip route del %s" % line)

    def configWanEm(self, session, start=2, num=100):
        for vlan_id in range(start, start + num):
            session.execute(("ip route add 10.21.%d.0/24 via " + lab_credentials.get('ip_1403') + " dev eth1") % vlan_id)

    def unConfigWanEm(self, session, start=2, num=100):
        for vlan_id in range(start, start + num):
            session.execute(("no ip route del 10.21.%d.10 via " + lab_credentials.get('ip_1404') + " dev eth1") % vlan_id)

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.wanemsession = createWanemCliSession()

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start+num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

    def configDHCPServerWanEm(self, session, start=2, num=100):
        template = '''ddns-update-style interim;
ignore client-updates;
subnet <redacted-ip> netmask 255.255.255.0 {
}
'''
        session.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % template)
        for vlan_id in range(start, start + num):
            item = '''subnet 10.21.%d.0 netmask 255.255.255.0 {
range 10.21.%d.10 10.21.%d.10;
option subnet-mask 255.255.255.0;
option routers 10.21.%d.1;
default-lease-time 300;
max-lease-time 300;
}
''' % (vlan_id, vlan_id, vlan_id, vlan_id)
            session.execute("echo '%s' >> /etc/dhcp/dhcpd.conf" % item)
        session.execute("service dhcpd stop")
        session.execute("service dhcpd start")
        session.execute("service dhcpd status")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="wan0", num=100, start=131, appliance_name="spc"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    vlan_id = str(i)
                    subInterface_data = {
                        "ip": "",
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": "",
                        "wanSide": True,
                        "lanSide": False,
                        "dhcp": True,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2] if appliance_name.startswith("spc") else self.sps[0])
        return ret

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
        self.removeRoutesOnWanEM()
        self.wanemsession.execute("service dhcpd stop")

