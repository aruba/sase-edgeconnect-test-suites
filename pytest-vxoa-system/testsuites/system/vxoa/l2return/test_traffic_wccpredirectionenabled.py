import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot

pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_traffic_wccpredirectionenabled,
    pytest.mark.skip()
]
class TesttrafficWccpRedirectionEnabled(ConfigurationCli, TestCase):
    """
    Test traffic/wccp status where wccp redirection is enabled in router mode.
    author: skandula
    vxoa-3849:Test traffic/wccp status where wccp redirection is enabled in router mode
    Mode:Router
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex('b'))
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wccp_adv = {}
        self.wccp_table = []
        self.rtrB1_g3 = self.tb_para['rtrB1-G3']  # <redacted-ip>
        self.service_group = [
            [51, self.rtrB1_g3, 'icmp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
            [52, self.rtrB1_g3, 'tcp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
            [53, self.rtrB1_g3, 'udp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable']
        ]
        self.exp_status = ["ACTIVE, DESIGNATED", "ACTIVE", "BACKUP, DESIGNATED", "BACKUP", "INIT, DESIGNATED", "INIT"]
    def test_traffic_wccpredirectionenabled(self):
        self.__configuration()
        self.__configWCCP()
        assert_true(self.__verifywccpstatus())
        self.__disable()
        self.__enable()  
        self.__trafficgeneration()
        #temp=self.__packetcapture()
        time.sleep(180)
        assert_true(self.__verifywccpstatus())
        #assert_true(self.__verification(temp))
    def __configuration(self):
        self.step.genStep('Delete existing Route Policies ')
        deleteRoutePolicies(self.spsession)
        self.step.genStep("configure default route policy with action as pass through unshaped")
        self.spsession.execute("route-map map1 10 match protocol ip any any")
        self.spsession.execute("route-map map1 10 set pass-through unshaped")  
    def __disable(self):
        self.step.genStep('Disable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender disable")
    def __enable(self):
        self.step.genStep('Enable Always send pass through traffic to the sender')
        self.spsession.execute("system passthru-to-sender enable")      
    def __trafficgeneration(self):
        self.step.genStep('Generate traffic from Tgb ===> Tga')
        pinging(self.tgs[1],self.tgs[0])
    def __configWCCP(self):
        self.step.genStep("Disable WCCP")
        self.spsession.execute("wccp disable")
        time.sleep(5)
        self.step.genStep("Add WCCP service group and fill all information.")
        for sg in self.service_group:
            self.spsession.execute("no wccp %s" % sg[0])
            self.spsession.execute("wccp %s router %s protocol %s interface %s priority %s forwarding-method %s weight %s" % (sg[0],sg[1],sg[2],sg[3],sg[4],sg[5],sg[6]))
            self.spsession.execute("wccp %s assignment-method %s assignment-detail %s" % (sg[0],sg[7],sg[8]))
            self.spsession.execute("wccp %s compatibility-mode %s" % (sg[0],sg[9]))
            self.spsession.execute("wccp %s force-l2-return %s" % (sg[0],sg[10]))
            self.spsession.execute("wccp %s admin up" % sg[0])
        self.step.genStep("Enable WCCP")
        self.spsession.execute("wccp enable")
        time.sleep(90)
        self.spsession.execute("show wccp detail")
    def __verifyWCCPStatus(self, spsession, expected):
        for sg in self.service_group:
            response = spsession.execute("show wccp %s" % sg[0])
            oper_state = re.findall(r'Oper State:\s+(.*)', response, re.M)[0].strip()
            self.step.genInfo("Service Group: %s, Oper State: %s, Expected: %s" % (sg[0], oper_state, expected))
            assert_equal(oper_state, expected)
    def __wccp(self):
        response = self.spsession.execute("show wccp detail")
        logging.info("'show wccp detail' output is:\n %s" % response)
        items = response.split('\n')
        items.pop(0)
        for item in items:
            item = item.split(':')
            if len(item) == 2:
                header = item[0].strip()
                value = item[1].strip()
                self.wccp_adv[header] = value
            else:
                if re.findall(r'\d+\.', item[0].strip()):
                  self.wccp_adv[header] += '\n' + item[0].strip()
    def __verifywccpstatus(self):
        for i in range(10):
            self.step.genStep('Verify wccp status')
            self.__wccp()
            if self.wccp_adv['Oper State'] == 'ACTIVE, DESIGNATED' :
               return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10) 
        return False
                 
    def __packetcapture(self):
        self.step.genStep('capture packets on the appliance')
        current_file_content = self.spsession.execute("tcpdump -c 100 -e -i wan0 icmp -B 4096").split('\n')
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
                            if mac[j][0]==mac[k][1] and mac[j][1] == mac[k][0]:
                                count = count + 1
                        if count >= 15:
                            break
        return count
    def __verification(self,count):
        if count >= 20 :
          self.step.genStep('Alwayssendpassthroughtraffictosender working as expected')
          return True
        else :
          self.step.genStep('Alwayssendpassthroughtraffictosender not working as expected')
          return False
    def tearDown(self):
        try:
            pingAbort(self.tgs[1])
            self.spsession.execute("system passthru-to-sender disable")
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

