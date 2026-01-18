import os
import sys
import tkinter as tk
from tkinter import ttk
import tkinter.messagebox as msgbox

# Check for urlkey.py existence at startup
if not os.path.exists(os.path.join(os.path.dirname(__file__), 'urlkey.py')):
	root = tk.Tk()
	root.withdraw()
	msgbox.showerror('Critical Error', 'Cannot find core file: urlkey.py.\nThe application will now exit.')
	root.destroy()
	sys.exit()

from modules import scriptZip
import connect
import uuid
from datetime import datetime

class SbConnectGUI:	
	def __init__(self, root):
		self.root = root
		root.title('sbConnect GUI')
		root.geometry('500x620+10+10')

		# Subject combobox
		lbl_subject = tk.Label(root, text='Subject:')
		lbl_subject.place(x=10, y=10)
		try:
			subject_values = connect.select_unique_column_values(connect.supabase, "subject")
			if not subject_values:
				subject_values = ['(no data)']
		except Exception as e:
			subject_values = [f'Error: {e}']
		self.cmb_subject = ttk.Combobox(root, values=subject_values)
		self.cmb_subject.place(x=80, y=10, width=150)
		if subject_values:
			self.cmb_subject.set(subject_values[0])

		# Type combobox (right of subject)
		lbl_type = tk.Label(root, text='Type:')
		lbl_type.place(x=250, y=10)
		try:
			type_values = connect.select_unique_column_values(connect.supabase, "type")
			if not type_values:
				type_values = ['(no data)']
		except Exception as e:
			type_values = [f'Error: {e}']
		self.cmb_type = ttk.Combobox(root, values=type_values)
		self.cmb_type.place(x=300, y=10, width=150)
		if type_values:
			self.cmb_type.set(type_values[0])

		self.cmb_subject.bind('<<ComboboxSelected>>', self.update_oneline_from_subject)
		self.cmb_type.bind('<<ComboboxSelected>>', self.update_oneline_from_type)

		# One-line textbox (below comboboxes)
		self.entry_oneline = tk.Entry(root)
		self.entry_oneline.place(x=10, y=32, width=480)

		# entry_oneline 초기값 설정
		initial_subject = self.cmb_subject.get() if self.cmb_subject.get() else ''
		initial_type = self.cmb_type.get() if self.cmb_type.get() else ''
		self.entry_oneline.insert(0, f"{initial_subject}/{initial_type}")

		# Data textbox (resizable, below one-line) + vertical scrollbar
		self.txt_data = tk.Text(root, height=10)
		self.scroll_data = tk.Scrollbar(root, orient='vertical', command=self.txt_data.yview)
		self.txt_data.config(yscrollcommand=self.scroll_data.set)
		self.txt_data.place(x=10, y=58, width=460, height=180)
		self.scroll_data.place(x=470, y=58, width=20, height=180)

		# Input button (below data textbox)
		self.btn_input = tk.Button(root, text='Insert', command=self.on_input)
		self.btn_input.place(x=400, y=242, width=50, height=28)

		# --- 조회용 subject/type 콤보박스와 Select 버튼 (한 줄) ---
		try:
			select_subject_values = connect.select_unique_column_values(connect.supabase, "subject")
			if not select_subject_values:
				select_subject_values = []
		except Exception as e:
			select_subject_values = [f'Error: {e}']
		select_subject_values = ['All'] + select_subject_values
		self.cmb_select_subject = ttk.Combobox(root, values=select_subject_values, width=15)
		self.cmb_select_subject.place(x=10, y=280)
		self.cmb_select_subject.set('All')

		try:
			select_type_values = connect.select_unique_column_values(connect.supabase, "type")
			if not select_type_values:
				select_type_values = []
		except Exception as e:
			select_type_values = [f'Error: {e}']
		select_type_values = ['All'] + select_type_values
		self.cmb_select_type = ttk.Combobox(root, values=select_type_values, width=15)
		self.cmb_select_type.place(x=170, y=280)
		self.cmb_select_type.set('All')

		# Select 버튼
		self.btn_select = tk.Button(root, text='Select', command=self.on_select)
		self.btn_select.place(x=330, y=280, width=60, height=25)



		# Result textbox (below select row) + vertical scrollbar
		self.txt_result = tk.Text(root, height=15, state='disabled')
		self.scroll_result = tk.Scrollbar(root, orient='vertical', command=self.txt_result.yview)

		self.txt_result.config(yscrollcommand=self.on_result_yscroll)
		self.txt_result.place(x=10, y=315, width=460, height=250)
		self.scroll_result.place(x=470, y=315, width=20, height=250)

		# 숫자만 입력받는 Entry (Delete 버튼 앞)
		vcmd = (root.register(lambda P: P.isdigit() or P == ""), '%P')
		self.entry_delete_id = tk.Entry(root, validate='key', validatecommand=vcmd)
		self.entry_delete_id.place(x=10, y=575, width=60, height=25)

		# Delete 버튼
		self.btn_delete = tk.Button(root, text='Delete', command=self.on_delete)
		self.btn_delete.place(x=80, y=575, width=60, height=25)

		# BackUp 버튼
		self.btn_backup = tk.Button(root, text='BackUp', command=self.on_backup)
		self.btn_backup.place(x=150, y=575, width=60, height=25)

		# 최초 조회
		self.on_select()
		
	def on_delete(self):
		# Entry에서 숫자 읽기
		id_str = self.entry_delete_id.get()
		if not id_str:
			msgbox.showwarning('Delete', 'Please enter an ID number.')
			return
		id_num = int(id_str)
		answer = msgbox.askyesno('Delete', f'{id_num} 삭제하시겠습니까?')
		if answer:
			result = connect.delete_anydbase(connect.supabase, {'id': id_num})
			if result:
				msgbox.showinfo('Delete', f'{id_num} 삭제되었습니다.')
				self.on_select()
			else:
				msgbox.showerror('Delete', f'{id_num} 삭제에 실패했습니다.')
		else:
			msgbox.showinfo('Delete', '삭제가 취소되었습니다.')
		self.entry_delete_id.delete(0, tk.END)

	def on_backup(self):
		answer = msgbox.askyesno('BackUp', '모든 데이터를 BackUp.json 파일로 백업하시겠습니까?')
		if not answer:
			msgbox.showinfo('BackUp', '백업이 취소되었습니다.')
			return
		import json
		try:
			results = connect.select_anydbase(connect.supabase)
			with open('BackUp.json', 'w', encoding='utf-8') as f:
				json.dump(results, f, ensure_ascii=False, indent=2)
			msgbox.showinfo('BackUp', '모든 데이터가 BackUp.json 파일로 백업되었습니다.')
		except Exception as e:
			msgbox.showerror('BackUp', f'백업 실패: {e}')
	

	def get_relative_time(self, ts):
		dt = None
		for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S'):
			try:
				dt = datetime.strptime(ts, fmt)
				break
			except Exception:
				continue
		if dt is None:
			return ts
		now = datetime.now()
		diff = now - dt
		seconds = diff.total_seconds()
		if seconds < 60:
			return f'{int(seconds)}초 전'
		elif seconds < 3600:
			return f'{int(seconds//60)}분 전'
		elif seconds < 86400:
			return f'{int(seconds//3600)}시간 전'
		elif seconds < 31536000:
			return f'{int(seconds//86400)}일 전'
		else:
			return f'{int(seconds//31536000)}년 전'
		
	def on_result_yscroll(self, *args):
			# 스크롤바 위치 업데이트
			self.scroll_result.set(*args)
			# yview가 가장 아래에 도달하면 알림
			if float(args[1]) == 1.0:
				self.on_result_scroll_end()
				
	def update_oneline_from_subject(self, event=None):
		current_type = self.cmb_type.get()
		self.entry_oneline.delete(0, tk.END)
		self.entry_oneline.insert(0, f"{self.cmb_subject.get()}/{current_type}")

	def on_result_scroll(self, event=None):
		# 스크롤이 가장 아래에 도달하면 실행
		if self.txt_result.yview()[1] == 1.0:
			self.on_result_scroll_end()

	def on_result_scroll_end(self):
		# 스크롤이 가장 아래에 도달했을 때 실행되는 함수
		text_content = self.txt_result.get('1.0', tk.END)
		dash_line_count = sum(1 for line in text_content.splitlines() if line.strip() and set(line.strip()) == {'-'})
		count = dash_line_count + 10
		subject = self.cmb_select_subject.get()
		type_ = self.cmb_select_type.get()
		results = connect.select_recent_by_subject_type(connect.supabase, subject, type_, count)
		if not results:
			return
		# txt_result 밑에 결과 추가
		self.txt_result.config(state='normal')
		for row in results:
			inserted_at = row.get('inserted_at', '')
			relative_time = self.get_relative_time(inserted_at)
			team_id = row.get('team_id', '')
			subject_val = row.get('subject', '')
			type_val = row.get('type', '')
			data_val = row.get('data', {})
			content = data_val.get('content', '') if isinstance(data_val, dict) else ''
			row_id = row.get('id', '')
			try:
				decompressed = scriptZip.compress_or_decompress(content)
			except Exception:
				decompressed = str(content)
			self.txt_result.insert(tk.END, f"{row_id}. {relative_time} / {team_id} / {subject_val} / {type_val}\n")
			self.txt_result.insert(tk.END, f"{decompressed}\n")
			self.txt_result.insert(tk.END, '-'*65 + '\n')
		self.txt_result.config(state='disabled')

	def update_oneline_from_type(self, event=None):
		current_subject = self.cmb_subject.get()
		self.entry_oneline.delete(0, tk.END)
		self.entry_oneline.insert(0, f"{current_subject}/{self.cmb_type.get()}")

	def on_input(self):
		self.btn_input.config(state='disabled')  # 중복 입력 방지
		try:
			oneline = self.entry_oneline.get()
			# '/' 기준 분리
			if '/' in oneline:
				subject, type_ = oneline.split('/', 1)
				subject = subject.strip()
				type_ = type_.strip()
			else:
				subject = oneline.strip()
				type_ = ''
			data = self.txt_data.get('1.0', tk.END).strip()
			compressed_data = scriptZip.compress_or_decompress(data)
			insert_data = {
				"team_id":  int(str(uuid.getnode())[:6]),
				"subject": subject,
				"type": type_,
				"data": {"content": compressed_data}
			}
			result = connect.insert_anydbase(connect.supabase, insert_data)
			if result is not None:
				msgbox.showinfo("Insert", "Insert success!")
				self.txt_data.delete('1.0', tk.END)
		except Exception as e:
			msgbox.showerror("Error", f"Insert failed: {e}")
		finally:
			self.btn_input.config(state='normal')


	def on_select(self):
		subject = self.cmb_select_subject.get()
		type_ = self.cmb_select_type.get()
		try:
			results = connect.select_recent_by_subject_type(connect.supabase, subject, type_, 10)
		except Exception as e:
			results = []
		self.txt_result.config(state='normal')
		self.txt_result.delete('1.0', tk.END)
		if not results:
			self.txt_result.insert(tk.END, 'No data found.')
		else:
			for row in results:
				inserted_at = row.get('inserted_at', '')
				relative_time = self.get_relative_time(inserted_at)
				team_id = row.get('team_id', '')
				subject_val = row.get('subject', '')
				type_val = row.get('type', '')
				data_val = row.get('data', {})
				content = data_val.get('content', '') if isinstance(data_val, dict) else ''
				row_id = row.get('id', '')
				try:
					decompressed = scriptZip.compress_or_decompress(content)
				except Exception:
					decompressed = str(content)
				self.txt_result.insert(tk.END, f"{row_id}. {relative_time} / {team_id} / {subject_val} / {type_val}\n")
				self.txt_result.insert(tk.END, f"{decompressed}\n")
				self.txt_result.insert(tk.END, '-'*65 + '\n')
		self.txt_result.config(state='disabled')


if __name__ == '__main__':
	root = tk.Tk()
	app = SbConnectGUI(root)
	root.mainloop()