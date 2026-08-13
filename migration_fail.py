class Migration(migrations.Migration):
    dependencies = [('post', '0059_previous')]
    operations = [
        migrations.AddField(
            model_name='post',
            name='content_hash',
            field=models.CharField(max_length=64, null=True, blank=True)
        ),
    ]