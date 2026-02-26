(function($) {
$(document).ready(function() {
    $ = django.jQuery;
    $('#id_type').change(function() {
        var item=$(this);
        if (item === 'option')
            $('#options-group').show();
        else
            $('#options-group').hide();
});
});
}($));