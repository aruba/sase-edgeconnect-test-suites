import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import pdb
pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_traffic_tunneldown_fallbackpassthrough_bridge,
    pytest.mark.skip()
]
class TestTrafficTunnelDownFallbackPassThroughBridge(ConfigurationCli, TestCase):
    """
    Test functionality using default route policy as auto optimized and admin down tunnel
    vxoa-3843:Test functionality using default route policy as auto optimized and admin down tunnel
    Mode:Bridge 
    author: skandula
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('c'))
        # VXOA
        self.beyond_82 = compareApplianceVersion(self.spsession, '8.2')
        # To see any packets you will need to tcpdump the bridge ports, not the BVI device itself on VXOA 8.2+.
        self.bvi_if = 'lan0' if self.beyond_82 else 'bvi0'

        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getApplianceByIndex('c')]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sys_mode = getSystemMode(self.spsessions[0])
        self.spa_ip = None
        self.spb_ip = None
        self.oldSpaIp = None
    def test_traffic_tunneldown_fallbackpassthrough_bridge(self):
        self.__disable()
        self.__configuration()
        self.tunnels = self.__createIPSecTunnels()
        time.sleep(60)
        self.__enable()
        time.sleep(60)
        assert_true(self.__verifyTunnelStatus(self.drive_data['ipsec_stat'][0]))
        self.__trafficgeneration()
        self.__tunneldown()
        time.sleep(10)
        temp=self.__packetcapture()
        assert_true(self.__verification(temp))
    def __configuration(self):
        self.step.genStep('Delete existing Route Policies')
        deleteRoutePolicies(self.spsession)
        self.step.genStep("configure default route policy with action as auto optimized")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set auto-optimize if-down pass-through-unshaped") 
    def __disable(self):        
        self.step.genStep('Disable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender disable")
    def __enable(self):
        self.step.genStep('Enable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender enable")   
    def __createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create ipsec tunnel between appliances.')
        tunnel_names = []
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            if self.sys_mode == self.drive_data['sys_mode'][1]:
                self.spa_ip = self.tb_para['SP1_APPIP'].strip()#spa_wan0
                self.spb_ip = self.tb_para['SP3_APPIP'].strip()#spb_wan0
            else:
                self.spa_ip = self.tgs[1]['app_ip'].strip()#spa_tga
                self.spb_ip = self.tgs[3]['app_ip'].strip()#spb_tgb
            self.oldSpaIp = self.spa_ip
            local_ip = self.spa_ip if i == 0 else self.spb_ip
            remote_ip = self.spb_ip if i == 0 else self.spa_ip
            name = "%s_tunnel" % (hostname)
            self.step.genInfo("%s_tunnel   local ip: %s  remote ip: %s" % (name, local_ip, remote_ip))
            tunnel_names.append(name)
            sess.execute("interface tunnel %s create appliance-ip %s" % (name, remote_ip))
            sess.execute("interface tunnel %s ipsec enable" % (name))
            sess.execute("interface tunnel %s admin up" % name)
        return tunnel_names    
    def __verifyTunnelStatus(self, status):
        for i in range(30):
            self.step.genStep('Verify status is changed to "%s".' % status)
            response = getTunnelInfo(self.spsessions[1])
            if response['Oper'] == status:
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10)
        return False              
    def __tunneldown(self):
        self.step.genStep("tunnel : %s admin down"%(self.tunnels[1]))
        self.spsession.execute("interface tunnel %s admin down " % (self.tunnels[1]))
    def __tunnelup(self):
        self.step.genStep("tunnel : %s admin up"%(self.tunnels[0]))
        self.spsession.execute("interface tunnel %s admin up " % (self.tunnels[0]))  
    def __trafficgeneration(self):
        self.step.genStep('Generate traffic from Tgc ===> Tga')
        pinging(self.tgs[2],self.tgs[0])
    def __packetcapture(self):
        self.step.genStep('capture packets on the appliance')
        current_file_content = self.spsession.execute("tcpdump -c 500 -e -i %s icmp -B 4096" % self.bvi_if).split('\n')
        ip,mac,seq,type={},{},{},{}   
        i,count=1,0                 
        for packet in current_file_content[3:-1]:
            ip[i]=  re.findall( r'[0-9]+(?:\.[0-9]+){3}', packet)
            mac[i] =  re.findall(re.compile(r'(?:[0-9a-fA-F]:?){12}'),packet)
            seq[i] = re.findall(r' seq \d+',packet)
            type[i]= re.findall( r'.* echo (.*?) .*', packet, re.M|re.I)
            i=i+1
        for j in list(seq.keys()):
            for k in list(seq.keys())[j:]:
                if type[j]== type[k]:
                    if seq[k] == seq[j] and seq[k] and seq[j]:
                        if ip[j] == ip[k]:
                            count = count + 1
                            if count >= 15:
                                break
        self.step.genInfo('ip: %s' % ip)
        self.step.genInfo('mac: %s' % mac)
        self.step.genInfo('seq: %s' % seq)
        self.step.genInfo('type: %s' % type)
        self.step.genInfo('count: %s' % count)
        return count
    def __verification(self,count):
        if count >=15 :
            self.step.genStep('Alwayssendpassthroughtraffictosender  working as expected')
            return True
        else :
            self.step.genStep('Alwayssendpassthroughtraffictosender not working as expected')
            return False
    def tearDown(self):
        try:
            pingAbort(self.tgs[2])
            self.__tunnelup()
            self.spsession.execute("system passthru-to-sender disable")
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
