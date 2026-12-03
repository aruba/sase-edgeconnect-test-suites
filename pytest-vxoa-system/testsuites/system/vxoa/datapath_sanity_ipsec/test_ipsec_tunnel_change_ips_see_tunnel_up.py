import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.datapath_sanity,
    pytest.mark.datapath_sanity_ipsec,
    pytest.mark.test_ipsec_tunnel_change_ips_see_tunnel_up
]
class IPSecTunnelChangeIPsSeeTunnelUP(TestCase):
    """
    vxoa-3552:IPSec Tunnel - Change IPs on appliance and see if IPSec tunnel comes up
    (ILRM, bridge, DHRM)
    Steps:
	1.Create Ipsec tunnel between SP1 and SP2
	2.Verify that tunnel come up
	3.Change Ip of appliance A(The same network segment eg: from <redacted-ip> to <redacted-ip>)
	4.Verify the tunnel down
	5.Delete tunnels in appliance A and appliance B
	6.Add new IPsec tunnel
	7.Verify the tunnel up

    author: xkong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # Login to tg1 & tg2
        self.tgs = createAllTgInfos()
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_ip = None
        self.spb_ip = None
        self.oldSpaIp = None

    def test_IPSecTunnelChangeIPsSeeTunnelUP(self):
        self.step.genStep("Create IPsec tunnels")
        self.tunnels = self.__createIPSecTunnels()
        time.sleep(20)

        #Verify that tunnel state changes to up
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))

        #Change interface Ip of appliance
        self.__modifyInterfacesIP()

        time.sleep(60)

        #Verify that tunnel state changes to down (Down - Bad Local IP)
        #assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][2]))
        # tunnel deleted by gms

        #self.step.genStep("Delete original tunnels")
        #deleteTunnel(self.spsessions)

        self.step.genStep("Create new IPsec tunnels")
        self.tunnels = self.__createIPSecTunnels(True)

        #Verify that tunnel state changes to up
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))

    #Create IPSec Tunnel between SP1 and SP2
    def __createIPSecTunnels(self, isNewTunnel= False):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create ipsec tunnel between appliances.')
        tunnel_names = []
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            if self.sys_mode == self.drive_data['sys_mode'][1]:
                self.spa_ip = self.tb_para['SP1_APPIP'].strip()#spa_wan0
                self.spb_ip = self.tb_para['SP2_APPIP'].strip()#spb_wan0
            else:
                self.spa_ip = self.tgs[0]['app_ip'].strip()#spa_tga
                self.spb_ip = self.tgs[1]['app_ip'].strip()#spb_tgb
            self.oldSpaIp = self.spa_ip
            if isNewTunnel:
                self.spa_ip = self.__getNewIP()
            local_ip = self.spa_ip if i == 0 else self.spb_ip
            remote_ip = self.spb_ip if i == 0 else self.spa_ip
            name = "%s_tunnel" % (hostname)
            self.step.genInfo("%s_tunnel   local ip: %s  remote ip: %s" % (name, local_ip, remote_ip))
            tunnel_names.append(name)
            sess.execute("interface tunnel %s create appliance-ip %s" % (name, remote_ip))
            sess.execute("interface tunnel %s ipsec enable" % (name))
            sess.execute("interface tunnel %s admin up" % name)
            sess.execute("interface tunnel %s gms-marked" % name)
        return tunnel_names

    def __getNewIP(self):
        return '.'.join(re.split(r'\.',self.spa_ip)[0:3]) + "." + str(int(re.split(r'\.', self.spa_ip)[3]) + 1)

    def __modifyInterfacesIP(self, isResore = False):
        self.step.genStep("Change interface Ip of appliance")
        ipValue = self.__getNewIP()
        self.step.genInfo(ipValue)
        json_data = applianceGet(RestURL.DEPLOYMENT)
        self.step.genInfo(json_data)
        if isResore:
            self.step.genInfo('Get old IP: %s'%(self.oldSpaIp))
            ipValue = self.oldSpaIp
            if self.sys_mode == self.drive_data['sys_mode'][0]:
                json_data["modeIfs"][0]["applianceIPs"][0]["ip"] = self.oldSpaIp
            else:
                json_data["modeIfs"][2]["applianceIPs"][0]["ip"] = self.oldSpaIp
        else:
            ipValue = self.__getNewIP()
            if self.sys_mode == self.drive_data['sys_mode'][0]:
                json_data["modeIfs"][0]["applianceIPs"][0]["ip"] = ipValue
            else:
                json_data["modeIfs"][2]["applianceIPs"][0]["ip"] = ipValue
        re = appliancePost(RestURL.DEPLOYMENT, json_data)
        time.sleep(10)

        self.step.genStep("Verify the interface ip has been changed")
        new_json_data = applianceGet(RestURL.DEPLOYMENT)
        if self.sys_mode == self.drive_data['sys_mode'][0]:
            new_ip = new_json_data["modeIfs"][0]["applianceIPs"][0]["ip"].encode('raw_unicode_escape')
        else:
            new_ip = new_json_data["modeIfs"][2]["applianceIPs"][0]["ip"].encode('raw_unicode_escape')
        self.step.genInfo('New appliance ip: %s' % (new_ip))
        assert_equal(new_ip.decode(), ipValue)

    def __verifyTunnelStatus(self, status):
        for i in range(10):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[0])
            if status in response['Oper']:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False

    def tearDown(self):
        try:
            self.step.genStep("Restore interface ip.")
            self.__modifyInterfacesIP(True)
            self.step.genStep("Clear all tg information.")
            clearAllTgInfos(self.tgs)
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
