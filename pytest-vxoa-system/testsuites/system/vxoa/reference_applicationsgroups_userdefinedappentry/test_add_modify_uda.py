import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.reference_applicationsgroups_userdefinedappentry,
    pytest.mark.TestAddModifyUDAs
]
class TestAddModifyUDAs(TestCase):
    """
    Testing adding UDAs with web UI.
    author: ekundel
    Testlink: vxoa-2689
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.initialRule = 5
        self.totalApps = 5
        self.maxIp = 2
        self.maxPort = 2
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.udas = []
        
    def __verifyUDAs(self):
        self.step.genStep("Verify the UDAs are equal to the data from Rest API")
        rest_data = self.__getUDAByRestURL()
        ui_data = self.udas
        self.step.genInfo("Verify UDAs Rest API: {0} WebUI {1}".format(rest_data, ui_data))
        assert_true(assertRecordsEqual(rest_data, ui_data))
    
    def __getUDAByRestURL(self):
        rest_data = []
        if compareApplianceVersion(self.spsession,'8.1.8'):
            raw_data=getGmsRestSession('applicationDefinition?base=compoundClassification&resourceKey=userDefined')

            columns = ['id', 'name', 'protocol','src_ip','src_port','dst_ip', 'dst_port', 'dscp', 'vlan']
        else:
            raw_data = applianceGet(RestURL.USER_APPS)
            columns = ['self', 'name', 'proto','src_ip_range','src_port_range','dst_ip_range', 'dst_port_range', 'dscp', 'vlan']
        for key,raw_entry in list(raw_data.items()):
            entry = []
            list(map(lambda x: entry.append(str(raw_entry[x])), columns))
            rest_data.append(entry)
        return rest_data
    
    def __delApp(self):
        if compareApplianceVersion(self.spsession, '8.1.8'):
            #udas=list(getGmsRestSession('applicationDefinition/compoundClassification/?resourceKey=userDefined').keys())
            udas = list(getGmsRestSession('applicationDefinition?base=compoundClassification&resourceKey=userDefined').keys())
            udas.sort(reverse=True)
            for uda in udas:
                if 'result' in uda:
                    continue
                deleteGmsRestSession('applicationDefinition/compoundClassification?id=%s'%(uda))
        else:
            udas = list(applianceGet(RestURL.USER_APPS).keys())
            for uda in udas: self.spsession.execute("no application %s" % uda)


    def __addApp(self, app):
        id=app+1
        pri = app + int(self.initialRule)
        appName = 'appTest{0}'.format(app)
        self.step.genStep('Add UDA with prioity({0}) and name({1})'.format(pri, appName))
        ipAddr = 1
        srcIp = (lab_credentials.get('ip_0591') + '/24')
        dstIp = (lab_credentials.get('ip_0590') + '/24')
        maxIp = int(self.maxIp)
        while ipAddr < maxIp:
            srcIp = srcIp + ',10.{0}.109.0/24'.format(ipAddr)
            dstIp = dstIp + ',10.{0}.110.0/24'.format(ipAddr)
            ipAddr += 1
        
        port = 1
        srcPort = 22
        sourcePt = '22'
        dstPort = 5100
        destPort = '5100'
        maxPort = int(self.maxPort)
        
        while port < maxPort:
            sourcePt = sourcePt + ',{0}'.format(srcPort+port)
            destPort = destPort + ',{0}'.format(dstPort+port)
            port += 1
        
        vlan = 'lan0.%s' % pri
        
        if compareApplianceVersion(self.spsession,'8.1.8'):
            udaData = {"appType": 6, "id":id, "name": appName, "confidence": 100,
                   "disabled": "false", "protocol": 'tcp',"src_port":sourcePt, "dst_port": destPort,
                    "src_ip":srcIp, "dst_ip":dstIp,"vlan":vlan, "dscp": "be"}
            postGmsRestSession('applicationDefinition/compoundClassification?id=%s' % (id), udaData)
            self.udas.append([str(id),appName,'tcp',srcIp,sourcePt,dstIp,destPort,'be',vlan])
        else:
            self.spsession.execute("application %s %s protocol %s src-ip %s src-port %s dst-ip %s dst-port %s dscp %s vlan %s" % (pri,appName,'tcp',srcIp,sourcePt,dstIp,destPort,'be',vlan))
            self.udas.append([str(pri),appName,'tcp',srcIp,sourcePt,dstIp,destPort,'be',vlan])



    def test_AddModifyUDAs(self):
        self.step.genStep("Remove all UDAs if needed before adding")
        self.__delApp()
        app = 0
        totalApps = int(self.totalApps)
        while app < totalApps:
            self.__addApp(app)
            app += 1
        self.__verifyUDAs()
        
    def tearDown(self):
        try:
            self.step.genStep("Remove all UDAs")
            self.__delApp()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
