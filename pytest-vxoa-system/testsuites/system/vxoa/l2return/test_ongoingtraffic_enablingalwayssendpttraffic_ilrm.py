import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.cli.configurationcli import ConfigurationCli
from session import waitForAppliancesToReboot
import pdb

pytestmark = [
    pytest.mark.systemtest_vxoa_l2return,
    pytest.mark.test_ongoingtraffic_enablealwayssendpttraffic_ilrm,
    pytest.mark.skip()
]
class TestOngoingtrafficEnableAlwayssendpttrafficilrm(ConfigurationCli, TestCase):
    """
    Test ongoing traffic enabling the Alwayssendpassthroughtraffictosender.
     vxoa-3792:Test ongoing traffic enabling the l2 return on inline-route mode
    Mode : ILRM
    author: skandula
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tgs = createAllTgInfos()
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.wccp_adv = {}
        self.wccp_table = []
        self.rtrA1_g4 = (lab_credentials.get('ip_1111'))
        self.service_group = [
            [51, self.rtrA1_g4, 'icmp', 'lan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
            [52, self.rtrA1_g4, 'tcp', 'lan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
            [53, self.rtrA1_g4, 'udp', 'lan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable']
        ]
        self.exp_status = ["ACTIVE, DESIGNATED", "ACTIVE", "BACKUP, DESIGNATED", "BACKUP", "INIT, DESIGNATED", "INIT"]

    def test_ongoingtraffic_enablealwayssendpttraffic_ilrm(self):
        self.__disable()
        self.__configuration()
        self.__configWCCP()
        self.__trafficgeneration()
        time.sleep(10)
        self.__enable()
        assert_true(self.__verifywccpstatus())
        temp=self.__packetcapture()
        assert_true(self.__verification(temp))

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
        self.step.genStep('Generate traffic from tga to tga2')
        pinging(self.tgs[0],self.tgs[4])

    def __packetcapture(self):
        self.step.genStep('capture packets on the appliance')
        current_file_content = self.spsession.execute("tcpdump -c 100 -e -i lan0 icmp -B 4096").split('\n')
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
        self.step.genInfo('ip: %s' % ip)
        self.step.genInfo('mac: %s' % mac)
        self.step.genInfo('seq: %s' % seq)
        self.step.genInfo('type: %s' % type)
        self.step.genInfo('count: %s' % count)
        return count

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
        for i in range(30):
            self.step.genInfo('The %s time to verify wccp status' % (i+1))
            self.__wccp()
            if self.wccp_adv['Oper State'] == 'ACTIVE, DESIGNATED' :
                return True
            self.step.genInfo('Wait for 10 seconds.')
            time.sleep(10) 
        return False

    def __verification(self,count):
        if count >=15 :
            self.step.genStep('Alwayssendpassthroughtraffictosender working as expected')
            return True
        else :
            self.step.genStep('Alwayssendpassthroughtraffictosender not working as expected')
            return False

    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            self.__disable()
            deleteRoutePolicies(self.spsession)
            self.step.genStep("Close sp sessions")
            self.spsession.close()
            self.step.genStep("Cleanup")
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
