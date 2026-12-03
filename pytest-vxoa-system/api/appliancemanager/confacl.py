from api.appliancemanager.policy import Policy
from api.common.appliancerestsession import applianceGet, RestURL

class Acl(Policy):
    def __init__(self):
        super(Acl, self).__init__(["Configuration", "Access Lists"])
        self.el = self.be.el['vxoa_conf_acl']
        self.tb(index=self.el['table hdr_prio'])
    
    def parseACLRest(self, other_app='no'):
        rest = applianceGet(RestURL.ACLS, other_app='no')
        results = {}
        for map_name in list(rest.keys()):
            results[map_name] = []
            for rule in list(rest[map_name]['entry'].values()):
                desc = self.parseMatchCriteria(rule)
                permit = 'permit' if rule['permit'] else 'deny'
                results[map_name].append([str(rule['self']), desc, permit, rule['comment']])
        return results
    
    def delAllACLs(self):
        """
        Delete all ACLs
        """
        el = self.be.el['vxoa_conf_acl']
        options = self.be.select(comment='ACLs', section=self.be.icon(attr=el['icon hdr_ctn']).loc).options
        for i in range(len(options)):
            self.be.button(ui_name=el['button def_del_acl']).click(2)
            self.be.button(ui_name=el['button del'], section=self.be.icon(attr=el['icon del_dialog'], ignore_hidden=True).loc).click(2)
        self.be.button(ui_name=el['button def_apply']).click()
        self.waitWaitingDialogInvisiable()
