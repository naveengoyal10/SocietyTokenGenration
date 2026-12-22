from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from openpyxl import load_workbook

from .forms import FamilyForm
from .models import Family


@login_required
def family_list(request):
    qs = Family.objects.all()
    if request.GET.get('q'):
        q = request.GET['q']
        qs = qs.filter(flat_number__icontains=q) | qs.filter(family_name__icontains=q)
    if request.GET.get('status'):
        qs = qs.filter(payment_status=request.GET['status'])
    return render(request, 'families/list.html', {'families': qs})


@login_required
def family_create(request):
    form = FamilyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Family added successfully.')
        return redirect('family_list')
    return render(request, 'families/form.html', {'form': form, 'title': 'Add Family'})


@login_required
def family_edit(request, pk):
    family = get_object_or_404(Family, pk=pk)
    form = FamilyForm(request.POST or None, instance=family)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Family updated successfully.')
        return redirect('family_list')
    return render(request, 'families/form.html', {'form': form, 'title': 'Edit Family'})


@login_required
def family_delete(request, pk):
    family = get_object_or_404(Family, pk=pk)
    if request.method == 'POST':
        family.delete()
        messages.success(request, 'Family deleted.')
        return redirect('family_list')
    return render(request, 'families/confirm_delete.html', {'family': family})


@login_required
def excel_upload(request):
    preview = request.session.pop('excel_preview', None)
    if request.method == 'POST' and 'preview' in request.POST:
        upload = request.FILES.get('excel_file')
        if not upload or not upload.name.lower().endswith('.xlsx'):
            messages.error(request, 'Please upload a valid .xlsx file.')
            return redirect('excel_upload')
        try:
            wb = load_workbook(upload, data_only=True)
            ws = wb.active
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                raise ValueError('The workbook is empty.')
            headers = [str(v).strip().lower().replace(' ', '_') if v else '' for v in rows[0]]
            required = {'flat_number', 'family_name', 'contact_number', 'members', 'amount', 'payment_status'}
            if not required.issubset(set(headers)):
                raise ValueError('Missing required columns: Flat Number, Family Name, Contact Number, Members, Amount, Payment Status')
            seen = set()
            records = []
            errors = []
            for line, values in enumerate(rows[1:], start=2):
                data = dict(zip(headers, values))
                flat = str(data.get('flat_number') or '').strip()
                if not flat:
                    errors.append(f'Row {line}: Flat number is required')
                    continue
                duplicate = flat in seen or Family.objects.filter(flat_number__iexact=flat).exists()
                seen.add(flat)
                records.append({
                    'flat_number': flat,
                    'family_name': str(data.get('family_name') or '').strip(),
                    'contact_number': str(data.get('contact_number') or '').strip(),
                    'number_of_members': data.get('members') or 1,
                    'amount': data.get('amount') or 0,
                    'payment_status': 'Paid' if str(data.get('payment_status')).strip().lower() == 'paid' else 'Pending',
                    'duplicate': duplicate
                })
            request.session['excel_preview'] = records
            preview = records
            messages.warning(request, f'{len(errors)} validation error(s). Duplicate flats are marked.') if errors else None
        except Exception as exc:
            messages.error(request, str(exc))
    if request.method == 'POST' and 'import' in request.POST:
        records = request.session.pop('excel_preview', [])
        created = updated = 0
        with transaction.atomic():
            for data in records:
                data = {k: v for k, v in data.items() if k != 'duplicate'}
                obj, was_created = Family.objects.update_or_create(flat_number=data['flat_number'], defaults=data)
                created += int(was_created)
                updated += int(not was_created)
        messages.success(request, f'Import complete: {created} created, {updated} updated.')
        return redirect('family_list')
    return render(request, 'families/upload.html', {'preview': preview})
