from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL,applianceGet

class Shaper(ApplianceMgmt):
    def __init__(self):
        super(Shaper, self).__init__(["Configuration", "Shaper"])
        self.el = self.be.el['vxoa_conf_shaper']
        self.tb(index=self.el['table hdr_id'])
        
    def deleteInterfaces(self, interfaces=None):
        """
        Delete all interfaces or some specified.
        interfaces: interfaces to be deleted, "None" means deleting all interfaces
        """
        sec = self.be.icon(attr=self.el['icon cmn_block'], ignore_hidden=True).xpath
        if interfaces is None:
            interfaces = self.be.select(ui_name=self.el['select shaper_name'], section=sec).options
            interfaces.remove(self.el['text interface_default'])
        elif not isinstance(interfaces, list):
            interfaces = interfaces.split()
        for interface in interfaces:
            self.be.select(ui_name=self.el['select shaper_name'], section=sec).set(interface)
            self.be.button(ui_name=self.el['button def_del_shaper'], section=sec).click(2)
            self.be.button(ui_name=self.el['button delete'], section=self.be.icon(attr=self.el['icon dlg'], ignore_hidden=True).xpath).click(2)
        self.be.button(ui_name=self.el['button apply']).click()
        self.waitWaitingDialogInvisiable()

    #def getShaperByRestURL(self, kbps=True, other_app='no', direction='outbound'):
        #"""
        #Get Wan Max Bandwidth and Traffic Classes by Rest URL.
        #kbps: True, Min/Max Bandwidth returned with 'kbps' as unit
              #False, Min/Max Bandwidth returned with 'mbps' as unit
        #"""
        #if direction == 'outbound':
            #shp_url = RestURL.SHAPERS
        #else:
            #shp_url = RestURL.SHAPERS_INBOUND
        #rest_data = applianceGet(shp_url, other_app)
        #results = {}
        #for interface in rest_data.keys():
            #results[interface] = {}
            #if 'traffic-class' not in rest_data[interface].keys():continue
            #results[interface]['max_bw'] = rest_data['wan']['max_bw'] if interface=='default' else rest_data[interface]['max_bw']
            #results[interface]['accuracy'] = rest_data[interface]['accuracy']
            #results[interface]['enable'] = rest_data[interface]['enable']
            #results[interface]['traffic-class'] = []
            #for id in rest_data[interface]['traffic-class'].keys():
                #d = rest_data[interface]['traffic-class'][id]
                #hdr = ['name', 'priority', 'min_bw', 'excess', 'max_bw', 'max_wait', 'flow_limit']
                #temp = map(lambda x: str(d[x]), hdr)
                #temp.insert(0, id)
                #temp_if = 'wan' if interface == 'default' else interface
                #min_bw = "%.0f" % round(float(d['min_bw']*rest_data[temp_if]['max_bw'])/100)
                #temp.insert(4, str(min_bw) if kbps else "%.2f" % (float(min_bw)/1000))
                #max_bw = "%.0f" % round(float(d['max_bw']*rest_data[temp_if]['max_bw'])/100)
                #temp.insert(7, str(max_bw) if kbps else "%.2f" % (float(max_bw)/1000))
                #results[interface]['traffic-class'].append(temp)
        #return results
    
    def getDynamicRateControlByRestURL(self, other_app='no'):
        """
        Get Dynamic Rate Control by Rest URL.
        """
        return applianceGet(RestURL.SYSTEM, other_app)['bw']['wan0']['rx_target']
    
    def getPassThroughMaxBWByRestURL(self, other_app='no'):
        """
        Get Pass-Through traffic Max Bandwidth by Rest URL.
        """
        return applianceGet(RestURL.TUNNELS, other_app)['pass-through']['max_bw']
        
