from .report import TabReport
from api.common.appliancerestsession import RestURL
from api.common.gmsrestsession import *
import logging
logger=logging.getLogger(__name__)

class DeploymentTab(TabReport):
    def __init__(self,default_view=True):
        super(DeploymentTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_deployment']]
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_deployment_summary']
            self.d_tb = self.tb(table=self.el['text deployment_details'])
        else:
            self.el = self.be.el['gms_deployment_details']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.DEPLOYMENT
        
    def parseLabels(self, rest):
        results = {'': ''}
        for label in rest['sysConfig']['ifLabels']['lan']:
            results[label['id']] = label['name']
        for label in rest['sysConfig']['ifLabels']['wan']:
            results[label['id']] = label['name']
        return results
    
    def parseDbsummary(self, rest):
        '''
        Return: [[ u'bridge', u'MPLS', u'Data'], [u'SEL8-VX1000B', u'bridge', '', '']]
        '''
        results = []
        labels = self.parseLabels(rest)
        lan_all=[]
        wan_all=[]
        lan_label=''
        wan_label=''
        wan_result=''
        lan_result=''
        if rest['sysConfig']['mode'] == 'bridge':
            for ifs in rest['modeIfs']:
                for ips in ifs['applianceIPs']:
                    for key in ips['brifs']:
                        if ips['brifs'][key]['lanSide']: 
                            lan_label = labels[ips['brifs'][key]['label']]
                            if lan_label != '' and lan_label !='None' and lan_label !=' ':
                                lan_all.append(lan_label)
                        if ips['brifs'][key]['wanSide']: 
                            wan_label = labels[ips['brifs'][key]['label']]
                            if wan_label != '' and wan_label !='None' and wan_label !=' ':
                                wan_all.append(wan_label) 
            wan_result = ", ".join(str(j) for j in wan_all)
            lan_result = ", ".join(str(j) for j in lan_all)
            results.append([rest['sysConfig']['mode'].capitalize(), wan_result, lan_result])
        elif rest['sysConfig']['useMgmt0']:
            lan_label = labels[rest['modeIfs'][0]['applianceIPs'][0]['label']]
            results.append(['Server', lan_label, ''])
        else:
            for ifs in rest['modeIfs']:
                for ips in ifs['applianceIPs']:
                    if 'lanSide' in ips and ips['lanSide']:
                        lan_result = labels[ips['label']]
                    else:
                        wan_result = labels[ips['label']]
            if rest['sysConfig']['inline']:
                mode = 'Inline Router'
            else:
                mode = 'Router'
            results.append([mode, wan_result, lan_result])
        logger.info("results =====: %s" % results)
        return results

    def parseRest(self, rest):
        if self.default_view:
            return self.parseDbsummary(rest)
        else:
            return self.parseDbDetails(rest)
    
    def parseDbDetails(self, rest):
        '''
        Return: [[u'wan0', '', '<redacted-ip>/24', 'WAN', u'<redacted-ip>', '', '0', '0', 'No', 'No', 'No'], [u'lan0', '', '', 'LAN', '', '', '0', '0', 'No', 'No', 'No'],
         [u'wan1', '', '<redacted-ip>/24', 'WAN', u'<redacted-ip>', '', '0', '0', 'No', 'No', 'No'], [u'lan1', '', '', 'LAN', '', '', '0', '0', 'No', 'No', 'No']]
        '''
        results = []
        labels = self.parseLabels(rest)
        fw_lb = {0:'Allow All', 1:'Harden', 2:'Stateful'}
        public_ip_rest = getGmsRestSession(GmsRestURL.INTERFACESTATE_NEPK %'0.NE')
        if rest['sysConfig']['mode'] == 'bridge':
            for ifs in rest['modeIfs']:
                for ips in ifs['applianceIPs']:
                    for key in ips['brifs']:
                        interface = key
                        ip_mask = ''
                        next_hop = ''
                        inbound = '0'
                        outbound = '0'
                        nat = 'No'
                        fw ='N/A'
                        dhcp = 'No'
                        if ips['brifs'][key]['lanSide']:
                            label = labels[ips['brifs'][key]['label']]
                            side = 'LAN'
                            public_ip = ''
                        if ips['brifs'][key]['wanSide']:
                            public_ip = public_ip_rest['ifInfo'][0]['publicIp']
                            label = labels[ips['brifs'][key]['label']]
                            ip_mask = ips['ip']+'/'+str(ips['mask'])
                            side = 'WAN'
                            next_hop = ips['wanNexthop']
                            inbound  = str(ips['brifs'][key]['maxBW']['inbound'])
                            outbound  = str(ips['brifs'][key]['maxBW']['outbound'])
                            nat = 'No' if ips['brifs'][key]['behindNAT'] == 'none' else 'Yes'
                            fw = fw_lb[ips['brifs'][key]['harden']]
                        results.append([interface,label,ip_mask,side,next_hop,public_ip,inbound,outbound,nat,fw,dhcp])
        elif rest['sysConfig']['useMgmt0']:
            lan_label = labels[rest['modeIfs'][0]['applianceIPs'][0]['label']]
            interface = rest['modeIfs'][0]['ifName']
            ip_mask = str(rest['modeIfs'][0]['applianceIPs'][0]['ip'])+'/'+str(rest['modeIfs'][0]['applianceIPs'][0]['mask'])
            wan_lan_side = 'WAN'
            next_hop = rest['modeIfs'][0]['applianceIPs'][0]['wanNexthop']
            public_ip= rest['modeIfs'][0]['applianceIPs'][0]['ip']
            outbound = str(rest['modeIfs'][0]['applianceIPs'][0]['maxBW']['outbound']) if 'outbound' in rest['modeIfs'][0]['applianceIPs'][0]['maxBW'] else '0'
            inbound = str(rest['modeIfs'][0]['applianceIPs'][0]['maxBW']['inbound']) if 'inbound' in rest['modeIfs'][0]['applianceIPs'][0]['maxBW'] else '0'
            nat = 'No' if rest['modeIfs'][0]['applianceIPs'][0]['behindNAT'] == 'none' else 'Yes'
            harden = 'N/A'
            dhcp = 'Yes' if rest['modeIfs'][0]['applianceIPs'][0]['dhcp'] else 'No'
            results.append([interface, lan_label, ip_mask,wan_lan_side,next_hop,public_ip,inbound,outbound,nat,harden,dhcp])
        else:
            for ifs in rest['modeIfs']:
                interface = ifs['ifName']
                for ips in ifs['applianceIPs']:
                    public_ip = ''
                    if 'lanSide' in ips and ips['lanSide']:
                        wan_lan_side = 'LAN'
                        harden = 'N/A'
                    else:
                        wan_lan_side = 'WAN'
                        harden = fw_lb[ips['harden']]
                    lan_label = labels[ips['label']]
                    ip_mask = str(ips['ip'])+'/'+str(ips['mask'])
                    next_hop = ips['wanNexthop']
                    inbound  = str(ips['maxBW']['inbound']) if 'inbound' in ips['maxBW'] else '0'
                    outbound  = str(ips['maxBW']['outbound']) if 'outbound' in ips['maxBW'] else '0'
                    nat = 'No' if ips['behindNAT']== 'none' else 'Yes'
                    dhcp = 'Yes' if ips['dhcp'] else 'No'
                    results.append([interface, lan_label, ip_mask,wan_lan_side,next_hop,public_ip,inbound,outbound,nat,harden,dhcp])
        logger.info("results =====: %s" % results)
        return results
